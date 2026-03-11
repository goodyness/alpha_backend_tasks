import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { QueueService } from './queue.service';
import { SummaryProcessor } from './summary.processor';
import { CandidateDocument } from '../entities/candidate-document.entity';
import { CandidateSummary } from '../entities/candidate-summary.entity';
import { LlmModule } from '../llm/llm.module';

@Module({
  imports: [
    TypeOrmModule.forFeature([CandidateDocument, CandidateSummary]),
    LlmModule,
  ],
  providers: [QueueService, SummaryProcessor],
  exports: [QueueService],
})
export class QueueModule {}
