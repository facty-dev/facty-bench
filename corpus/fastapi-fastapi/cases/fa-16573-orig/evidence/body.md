✨ Add support for combining query, header, and cookie parameter models

This addresses the use cases proposed in #12481 and #12944. Thanks @JSCU-CNI and @uriyyo for your work on this, and everyone who contributed examples and feedback! 🙏

I implemented this separately to cover some additional cases, including models with extra="forbid" combined with dependencies, shared parameter names with independent defaults and validation, and different header conversion settings for each model.

## AI Disclaimer

Made with the help of AI, using Codex with `gpt-6-astra`, manually reviewed.