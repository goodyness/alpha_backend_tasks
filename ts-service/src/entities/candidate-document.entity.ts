import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
  ManyToOne,
  OneToOne,
  JoinColumn,
} from 'typeorm';
import { SampleCandidate } from './sample-candidate.entity';
import { SampleWorkspace } from './sample-workspace.entity';

import { CandidateSummary } from './candidate-summary.entity';

@Entity('candidate_documents')
export class CandidateDocument {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column()
  fileName!: string;

  @Column('text')
  content!: string;

  @Column({ type: 'varchar', length: 64 })
  candidateId!: string;

  @Column({ type: 'varchar', length: 64 })
  workspaceId!: string;

  @ManyToOne(() => SampleCandidate)
  @JoinColumn({ name: 'candidateId' })
  candidate!: SampleCandidate;

  @ManyToOne(() => SampleWorkspace)
  @JoinColumn({ name: 'workspaceId' })
  workspace!: SampleWorkspace;

  @CreateDateColumn()
  createdAt!: Date;

  @UpdateDateColumn()
  updatedAt!: Date;

  @OneToOne(() => CandidateSummary, (summary) => summary.document)
  summary!: CandidateSummary;
}
