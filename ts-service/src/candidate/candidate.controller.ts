import {
  Controller,
  Post,
  Get,
  Body,
  Param,
  UseGuards,
  Request,
  ParseIntPipe,
} from '@nestjs/common';
import { FakeAuthGuard } from '../auth/fake-auth.guard';
import { AuthUser } from '../auth/auth.types';
import { CandidateService } from './candidate.service';
import { CreateCandidateDocumentDto, RequestSummaryDto, SummaryResponseDto } from './dto/candidate-document.dto';

@Controller('candidates')
@UseGuards(FakeAuthGuard)
export class CandidateController {
  constructor(private readonly candidateService: CandidateService) {}

  @Post('documents')
  async uploadDocument(
    @Request() req: any,
    @Body() dto: CreateCandidateDocumentDto,
  ) {
    const user = req.user as AuthUser;
    return this.candidateService.createDocument(user.workspaceId, dto);
  }

  @Post('documents/summarize')
  async requestSummary(
    @Request() req: any,
    @Body() dto: RequestSummaryDto,
  ) {
    const user = req.user as AuthUser;
    return this.candidateService.requestSummary(user.workspaceId, dto.documentId);
  }

  @Post('summarize')
  async requestSummaryAlias(
    @Request() req: any,
    @Body() dto: RequestSummaryDto,
  ) {
    return this.requestSummary(req, dto);
  }

  @Get('documents/:id/summary')
  async getSummary(
    @Request() req: any,
    @Param('id', ParseIntPipe) id: number,
  ): Promise<SummaryResponseDto> {
    const user = req.user as AuthUser;
    const summary = await this.candidateService.getSummary(user.workspaceId, id);
    
    return {
      id: summary.id,
      status: summary.status,
      summaryText: summary.summaryText || undefined,
      error: summary.error || undefined,
      createdAt: summary.createdAt,
      updatedAt: summary.updatedAt,
    };
  }

  @Get('summaries/:id')
  async getSummaryAlias(
    @Request() req: any,
    @Param('id', ParseIntPipe) id: number,
  ) {
    return this.getSummary(req, id);
  }
}
