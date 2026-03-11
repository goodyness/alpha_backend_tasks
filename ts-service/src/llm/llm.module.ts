import { Module } from '@nestjs/common';

import { GeminiSummarizationProvider } from './gemini-summarization.provider';
import { FakeSummarizationProvider } from './fake-summarization.provider';
import { SUMMARIZATION_PROVIDER } from './summarization-provider.interface';

@Module({
  providers: [
    GeminiSummarizationProvider,
    FakeSummarizationProvider,
    {
      provide: SUMMARIZATION_PROVIDER,
      useExisting: GeminiSummarizationProvider,
    },
  ],
  exports: [SUMMARIZATION_PROVIDER, GeminiSummarizationProvider, FakeSummarizationProvider],
})
export class LlmModule {}
