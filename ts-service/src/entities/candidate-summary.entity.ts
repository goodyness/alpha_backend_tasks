import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
  OneToOne,
  JoinColumn,
} from 'typeorm';
import { CandidateDocument } from './candidate-document.entity';

export enum SummaryStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

@Entity('candidate_summaries')
export class CandidateSummary {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column({
    type: 'varchar',
    default: SummaryStatus.PENDING,
  })
  status!: SummaryStatus;

  @Column({ type: 'text', nullable: true })
  summaryText!: string | null;

  @Column({ type: 'text', nullable: true })
  error!: string | null;

  @Column()
  documentId!: number;

  @OneToOne(() => CandidateDocument, (doc) => doc.summary)
  @JoinColumn({ name: 'documentId' })
  document!: CandidateDocument;

  @CreateDateColumn()
  createdAt!: Date;

  @UpdateDateColumn()
  updatedAt!: Date;
}
