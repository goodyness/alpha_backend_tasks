import { Injectable, OnModuleInit, Inject } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { CandidateDocument } from '../entities/candidate-document.entity';
import { CandidateSummary, SummaryStatus } from '../entities/candidate-summary.entity';
import { QueueService, EnqueuedJob } from './queue.service';
import { SUMMARIZATION_PROVIDER, SummarizationProvider } from '../llm/summarization-provider.interface';

@Injectable()
export class SummaryProcessor implements OnModuleInit {
  private isProcessing = false;

  constructor(
    @InjectRepository(CandidateDocument)
    private readonly documentRepository: Repository<CandidateDocument>,
    @InjectRepository(CandidateSummary)
    private readonly summaryRepository: Repository<CandidateSummary>,
    private readonly queueService: QueueService,
    @Inject(SUMMARIZATION_PROVIDER)
    private readonly summarizationProvider: SummarizationProvider,
  ) {}

  onModuleInit() {
    // Start the polling loop
    setInterval(() => this.processQueue(), 5000);
  }

  private async processQueue() {
    if (this.isProcessing) return;
    this.isProcessing = true;

    try {
      const jobs = this.queueService.getQueuedJobs();
      
      // For this simple implementation, we'll process all jobs currently in the queue
      // that are 'generate_summary' and not yet processed.
      // Since QueueService is just a list, we'll clear it after processing or use an index.
      // But actually, getQueuedJobs returns the list. Let's just process whatever is there.
      
      // Wait, a better way with the provided QueueService is to just process new jobs.
      // Since I can't easily modify QueueService to 'pop' jobs without seeing if other things use it,
      // I'll just check for PENDING summaries in the DB.
      
      const pendingSummaries = await this.summaryRepository.find({
        where: { status: SummaryStatus.PENDING },
        relations: ['document'],
      });

      for (const summary of pendingSummaries) {
        await this.processSummary(summary);
      }
    } catch (error) {
      console.error('Error in SummaryProcessor:', error);
    } finally {
      this.isProcessing = false;
    }
  }

  private async processSummary(summary: CandidateSummary) {
    try {
      summary.status = SummaryStatus.PROCESSING;
      await this.summaryRepository.save(summary);

      const result = await this.summarizationProvider.generateCandidateSummary({
        candidateId: summary.document.candidateId.toString(),
        documents: [summary.document.content],
      });

      summary.summaryText = JSON.stringify(result, null, 2);
      summary.status = SummaryStatus.COMPLETED;
      summary.error = null;
    } catch (error: any) {
      console.error(`Failed to process summary ${summary.id}:`, error);
      summary.status = SummaryStatus.FAILED;
      summary.error = error.message || 'Unknown error';
    } finally {
      await this.summaryRepository.save(summary);
    }
  }
}
