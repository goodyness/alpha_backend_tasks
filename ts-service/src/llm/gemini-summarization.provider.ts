import { Injectable, InternalServerErrorException } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { GoogleGenerativeAI } from '@google/generative-ai';
import {
  CandidateSummaryInput,
  CandidateSummaryResult,
  SummarizationProvider,
} from './summarization-provider.interface';

@Injectable()
export class GeminiSummarizationProvider implements SummarizationProvider {
  private readonly genAI: GoogleGenerativeAI;
  private readonly model: any;

  constructor(private readonly configService: ConfigService) {
    const apiKey = this.configService.get<string>('GEMINI_API_KEY');
    if (!apiKey) {
      throw new Error('GEMINI_API_KEY is not defined in environment variables');
    }
    this.genAI = new GoogleGenerativeAI(apiKey);
    this.model = this.genAI.getGenerativeModel({ model: 'gemini-2.5-flash' });
  }

  async generateCandidateSummary(
    input: CandidateSummaryInput,
  ): Promise<CandidateSummaryResult> {
    const prompt = `
      You are an expert recruiter. Analyze the following candidate documents and provide a structured summary.
      
      Candidate ID: ${input.candidateId}
      
      Documents:
      ${input.documents.join('\n\n---\n\n')}
      
      Return the result strictly in the following JSON format:
      {
        "score": number (0-100),
        "strengths": string[],
        "concerns": string[],
        "summary": "Full text summary of the candidate",
        "recommendedDecision": "advance" | "hold" | "reject"
      }
    `;

    try {
      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      // Extract JSON from the response (sometimes Gemini wraps it in code blocks)
      const jsonMatch = text.match(/\{[\s\S]*\}/);
      if (!jsonMatch) {
        throw new Error('Failed to extract JSON from Gemini response');
      }
      
      const parsedResult = JSON.parse(jsonMatch[0]) as CandidateSummaryResult;
      return parsedResult;
    } catch (error) {
      console.error('Gemini API Error:', error);
      throw new InternalServerErrorException('Failed to generate summary via Gemini');
    }
  }
}
