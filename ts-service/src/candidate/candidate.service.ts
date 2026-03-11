import {
  Injectable,
  NotFoundException,
  ForbiddenException,
} from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import {
  CandidateDocument,
} from '../entities/candidate-document.entity';
import {
  CandidateSummary,
  SummaryStatus,
} from '../entities/candidate-summary.entity';
import { SampleCandidate } from '../entities/sample-candidate.entity';
import { QueueService } from '../queue/queue.service';
import { CreateCandidateDocumentDto } from './dto/candidate-document.dto';

@Injectable()
export class CandidateService {
  constructor(
    @InjectRepository(CandidateDocument)
    private readonly documentRepository: Repository<CandidateDocument>,
    @InjectRepository(CandidateSummary)
    private readonly summaryRepository: Repository<CandidateSummary>,
    @InjectRepository(SampleCandidate)
    private readonly candidateRepository: Repository<SampleCandidate>,
    private readonly queueService: QueueService,
  ) {}

  async createDocument(
    workspaceId: string,
    dto: CreateCandidateDocumentDto,
  ): Promise<CandidateDocument> {
    const candidate = await this.candidateRepository.findOne({
      where: { id: dto.candidateId.toString() },
    });

    if (!candidate) {
      throw new NotFoundException(`Candidate with ID ${dto.candidateId} not found`);
    }

    if (candidate.workspaceId !== workspaceId) {
      throw new ForbiddenException('Candidate does not belong to this workspace');
    }

    let content = dto.content || dto.documentUrl || 'no_content_provided';

    if (dto.documentUrl) {
      try {
        const response = await fetch(dto.documentUrl);
        if (response.ok) {
          const text = await response.text();
          // Minimal check for HTML to avoid summarizing 404 pages or login screens as candidate content
          if (text.length > 0 && !text.toLowerCase().includes('<!doctype html>')) {
            content = text;
          }
        }
      } catch (error) {
        console.warn(`Failed to fetch content from ${dto.documentUrl}, falling back to original content.`, error);
      }
    }

    const document = this.documentRepository.create({
      fileName: dto.fileName || dto.documentType || 'unnamed_document',
      content: content,
      candidateId: candidate.id,
      workspaceId: workspaceId,
    });

    return this.documentRepository.save(document);
  }

  async requestSummary(
    workspaceId: string,
    documentId: number,
  ): Promise<CandidateSummary> {
    const document = await this.documentRepository.findOne({
      where: { id: documentId },
    });

    if (!document) {
      throw new NotFoundException(`Document with ID ${documentId} not found`);
    }

    if (document.workspaceId.toString() !== workspaceId) {
      throw new ForbiddenException('Document does not belong to this workspace');
    }

    let summary = await this.summaryRepository.findOne({
      where: { documentId },
    });

    if (summary) {
      if (summary.status === SummaryStatus.COMPLETED) {
        return summary;
      }
      // If it failed or is pending, we might want to retry. 
      // For this task, let's just update to pending and re-enqueue.
      summary.status = SummaryStatus.PENDING;
      summary.error = null;
      summary = await this.summaryRepository.save(summary);
    } else {
      summary = this.summaryRepository.create({
        documentId,
        status: SummaryStatus.PENDING,
      });
      summary = await this.summaryRepository.save(summary);
    }

    this.queueService.enqueue('generate_summary', {
      summaryId: summary.id,
      documentId: document.id,
    });

    return summary;
  }

  async getSummary(
    workspaceId: string,
    documentId: number,
  ): Promise<CandidateSummary> {
    const document = await this.documentRepository.findOne({
      where: { id: documentId },
    });

    if (!document) {
      throw new NotFoundException(`Document with ID ${documentId} not found`);
    }

    if (document.workspaceId.toString() !== workspaceId) {
      throw new ForbiddenException('Document does not belong to this workspace');
    }

    const summary = await this.summaryRepository.findOne({
      where: { documentId },
    });

    if (!summary) {
      throw new NotFoundException(`Summary for document ${documentId} not found`);
    }

    return summary;
  }
}
