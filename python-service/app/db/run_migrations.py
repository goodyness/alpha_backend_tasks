import argparse
import os
import sqlite3
from pathlib import Path
from typing import Any

import psycopg
from sqlalchemy.engine import make_url

from app.config import get_settings

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / 'db' / 'migrations'


def _get_database_url() -> str:
    database_url = os.getenv('DATABASE_URL') or get_settings().database_url
    if not database_url:
        raise RuntimeError('DATABASE_URL is required')
    return database_url


def _to_psycopg_conninfo(database_url: str) -> str:
    if database_url.startswith('postgresql+'):
        sqlalchemy_url = make_url(database_url)
        return sqlalchemy_url.set(drivername='postgresql').render_as_string(
            hide_password=False
        )
    return database_url


class DBConnection:
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.is_sqlite = database_url.startswith('sqlite')
        self.conn: Any = None

    def __enter__(self):
        if self.is_sqlite:
            # Handle sqlite:///path
            path = self.database_url.replace('sqlite:///', '')
            self.conn = sqlite3.connect(path)
        else:
            conninfo = _to_psycopg_conninfo(self.database_url)
            self.conn = psycopg.connect(conninfo)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            if exc_type is None:
                self.conn.commit()
            else:
                self.conn.rollback()
            self.conn.close()

    def execute(self, sql: str, params: tuple = ()) -> list[Any]:
        if self.is_sqlite:
            cursor = self.conn.cursor()
            if not params:
                cursor.executescript(sql)
                return []
            else:
                cursor.execute(sql, params)
                return cursor.fetchall()
        else:
            with self.conn.cursor() as cursor:
                cursor.execute(sql, params)
                try:
                    return cursor.fetchall()
                except psycopg.ProgrammingError:
                    return []

    def commit(self):
        self.conn.commit()


def _ensure_schema_migrations(db: DBConnection) -> None:
    db.execute(
        '''
        CREATE TABLE IF NOT EXISTS schema_migrations (
          filename TEXT PRIMARY KEY,
          applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        '''
    )
    db.commit()


def _applied_migrations(db: DBConnection) -> set[str]:
    rows = db.execute('SELECT filename FROM schema_migrations;')
    return {row[0] for row in rows}


def _apply_migration(db: DBConnection, filename: str, sql: str) -> None:
    db.execute(sql)
    db.execute(
        'INSERT INTO schema_migrations (filename) VALUES (? if self.is_sqlite else %s);'.replace('? if self.is_sqlite else %s', '?' if db.is_sqlite else '%s'),
        (filename,),
    )
    db.commit()


def _revert_migration(db: DBConnection, filename: str, sql: str) -> None:
    db.execute(sql)
    db.execute(
        'DELETE FROM schema_migrations WHERE filename = ?;'.replace('?', '?' if db.is_sqlite else '%s'),
        (filename,),
    )
    db.commit()


def _is_up_migration_filename(filename: str) -> bool:
    if filename.endswith('.down.sql'):
        return False
    return filename.endswith('.up.sql') or filename.endswith('.sql')


def _get_down_filename(up_filename: str) -> str:
    if up_filename.endswith('.up.sql'):
        return up_filename.replace('.up.sql', '.down.sql')
    if up_filename.endswith('.sql'):
        return up_filename[:-4] + '.down.sql'
    raise RuntimeError(f'Unsupported migration filename: {up_filename}')


def _read_migration_sql(path: Path, filename: str) -> str:
    sql = path.read_text(encoding='utf-8').strip()
    if not sql:
        raise RuntimeError(f'Migration file is empty: {filename}')
    return sql


def _apply_pending_migrations(db: DBConnection) -> int:
    applied = _applied_migrations(db)
    migration_files = sorted(
        path.name for path in MIGRATIONS_DIR.glob('*.sql') if _is_up_migration_filename(path.name)
    )

    applied_count = 0
    for filename in migration_files:
        if filename in applied:
            continue

        migration_path = MIGRATIONS_DIR / filename
        sql = _read_migration_sql(migration_path, filename)
        print(f'Applying migration: {filename}')
        _apply_migration(db, filename, sql)
        applied_count += 1

    return applied_count


def _latest_applied_migrations(db: DBConnection, steps: int) -> list[str]:
    sql = '''
        SELECT filename
        FROM schema_migrations
        ORDER BY applied_at DESC, filename DESC
        LIMIT ?;
    '''.replace('?', '?' if db.is_sqlite else '%s')
    rows = db.execute(sql, (steps,))
    return [row[0] for row in rows]


def _rollback_migrations(db: DBConnection, steps: int) -> int:
    filenames = _latest_applied_migrations(db, steps)
    if not filenames:
        print('No applied migrations to roll back.')
        return 0

    reverted_count = 0
    for filename in filenames:
        down_filename = _get_down_filename(filename)
        down_path = MIGRATIONS_DIR / down_filename
        if not down_path.exists():
            raise RuntimeError(
                f'Missing down migration file for {filename}: {down_filename}'
            )

        sql = _read_migration_sql(down_path, down_filename)
        print(f'Reverting migration: {filename} using {down_filename}')
        _revert_migration(db, filename, sql)
        reverted_count += 1

    return reverted_count


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Manual SQL migration runner')
    parser.add_argument(
        'command',
        nargs='?',
        choices=('up', 'down'),
        default='up',
        help='Migration direction: up (default) or down.',
    )
    parser.add_argument(
        '--steps',
        type=int,
        default=1,
        help='Number of latest migrations to roll back when command is down.',
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    if args.steps < 1:
        raise RuntimeError('--steps must be at least 1')

    database_url = _get_database_url()

    if not MIGRATIONS_DIR.exists():
        raise RuntimeError(f'Migrations directory not found: {MIGRATIONS_DIR}')

    with DBConnection(database_url) as db:
        _ensure_schema_migrations(db)

        if args.command == 'up':
            count = _apply_pending_migrations(db)
            print(f'Migrations complete. Applied: {count}.')
            return

        count = _rollback_migrations(db, args.steps)
        print(f'Rollback complete. Reverted: {count}.')


if __name__ == '__main__':
    main()
