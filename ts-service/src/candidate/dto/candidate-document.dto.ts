import { IsString, IsNotEmpty, IsNumber, IsOptional, MaxLength } from 'class-validator';
import { SummaryStatus } from '../../entities/candidate-summary.entity';

export class CreateCandidateDocumentDto {
  @IsString()
  @IsOptional()
  @MaxLength(255)
  fileName?: string;

  @IsString()
  @IsOptional()
  content?: string;

  @IsString()
  @IsOptional()
  documentUrl?: string;

  @IsString()
  @IsOptional()
  documentType?: string;

  @IsString()
  @IsNotEmpty()
  candidateId!: string;
}

export class RequestSummaryDto {
  @IsNumber()
  @IsNotEmpty()
  documentId!: number;
}

export class SummaryResponseDto {
  id!: number;
  status!: SummaryStatus;
  summaryText?: string;
  error?: string;
  createdAt!: Date;
  updatedAt!: Date;
}
