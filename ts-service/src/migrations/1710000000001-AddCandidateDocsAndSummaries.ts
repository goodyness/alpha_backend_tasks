import { MigrationInterface, QueryRunner, Table, TableForeignKey } from 'typeorm';

export class AddCandidateDocsAndSummaries1710000000001 implements MigrationInterface {
  public async up(queryRunner: QueryRunner): Promise<void> {
    const isSqlite = queryRunner.connection.options.type === 'sqlite';

    // Create candidate_documents table
    await queryRunner.createTable(
      new Table({
        name: 'candidate_documents',
        columns: [
          {
            name: 'id',
            type: isSqlite ? 'integer' : 'int',
            isPrimary: true,
            isGenerated: true,
            generationStrategy: 'increment' as any,
          },
          {
            name: 'fileName',
            type: 'varchar',
          },
          {
            name: 'content',
            type: 'text',
          },
          {
            name: 'candidateId',
            type: 'varchar',
            length: '64',
          },
          {
            name: 'workspaceId',
            type: 'varchar',
            length: '64',
          },
          {
            name: 'createdAt',
            type: isSqlite ? 'datetime' : 'timestamp',
            default: isSqlite ? 'CURRENT_TIMESTAMP' : 'now()',
          },
          {
            name: 'updatedAt',
            type: isSqlite ? 'datetime' : 'timestamp',
            default: isSqlite ? 'CURRENT_TIMESTAMP' : 'now()',
          },
        ],
      }),
      true,
    );

    // Create candidate_summaries table
    await queryRunner.createTable(
      new Table({
        name: 'candidate_summaries',
        columns: [
          {
            name: 'id',
            type: isSqlite ? 'integer' : 'int',
            isPrimary: true,
            isGenerated: true,
            generationStrategy: 'increment' as any,
          },
          {
            name: 'status',
            type: 'varchar',
            default: "'pending'",
          },
          {
            name: 'summaryText',
            type: 'text',
            isNullable: true,
          },
          {
            name: 'error',
            type: 'text',
            isNullable: true,
          },
          {
            name: 'documentId',
            type: isSqlite ? 'integer' : 'int',
            isUnique: true,
          },
          {
            name: 'createdAt',
            type: isSqlite ? 'datetime' : 'timestamp',
            default: isSqlite ? 'CURRENT_TIMESTAMP' : 'now()',
          },
          {
            name: 'updatedAt',
            type: isSqlite ? 'datetime' : 'timestamp',
            default: isSqlite ? 'CURRENT_TIMESTAMP' : 'now()',
          },
        ],
      }),
      true,
    );

    // Add Foreign Keys (manually for cross-DB compatibility if needed, but QueryRunner handles it well usually)
    await queryRunner.createForeignKey(
      'candidate_documents',
      new TableForeignKey({
        columnNames: ['candidateId'],
        referencedColumnNames: ['id'],
        referencedTableName: 'sample_candidates',
        onDelete: 'CASCADE',
      }),
    );

    await queryRunner.createForeignKey(
      'candidate_documents',
      new TableForeignKey({
        columnNames: ['workspaceId'],
        referencedColumnNames: ['id'],
        referencedTableName: 'sample_workspaces',
        onDelete: 'CASCADE',
      }),
    );

    await queryRunner.createForeignKey(
      'candidate_summaries',
      new TableForeignKey({
        columnNames: ['documentId'],
        referencedColumnNames: ['id'],
        referencedTableName: 'candidate_documents',
        onDelete: 'CASCADE',
      }),
    );
  }

  public async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.dropTable('candidate_summaries');
    await queryRunner.dropTable('candidate_documents');
  }
}
