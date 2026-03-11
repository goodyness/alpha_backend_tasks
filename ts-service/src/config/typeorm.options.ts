// @ts-nocheck
import { TypeOrmModuleOptions } from '@nestjs/typeorm';
import { DataSourceOptions } from 'typeorm';

import { SampleCandidate } from '../entities/sample-candidate.entity';
import { SampleWorkspace } from '../entities/sample-workspace.entity';
import { CandidateDocument } from '../entities/candidate-document.entity';
import { CandidateSummary } from '../entities/candidate-summary.entity';
import { InitialStarterEntities1710000000000 } from '../migrations/1710000000000-InitialStarterEntities';
import { AddCandidateDocsAndSummaries1710000000001 } from '../migrations/1710000000001-AddCandidateDocsAndSummaries';

export const defaultDatabaseUrl =
  'postgres://assessment_user:assessment_pass@localhost:5432/assessment_db';

export const getTypeOrmOptions = (
  databaseUrl: string,
): any => {
  const isSqlite = databaseUrl.startsWith('sqlite://');
  const baseOptions = {
    entities: [
      SampleWorkspace,
      SampleCandidate,
      CandidateDocument,
      CandidateSummary,
    ],
    migrations: [
      InitialStarterEntities1710000000000,
      AddCandidateDocsAndSummaries1710000000001,
    ],
    migrationsTableName: 'typeorm_migrations',
    synchronize: false,
    logging: false,
  };

  if (isSqlite) {
    const dbPath = databaseUrl.replace('sqlite://', '');
    return {
      type: 'sqlite',
      database: dbPath,
      ...baseOptions,
    } as any;
  }

  return {
    type: 'postgres',
    url: databaseUrl,
    ...baseOptions,
  };
};
