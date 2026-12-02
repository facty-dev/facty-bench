## Summary
- Honor the highest `q` value among equally specific redirect media ranges.
- Add a regression case for duplicate `text/plain` ranges.

## Tests
- `npx prettier --check packages/platform-node/adapters/node-request.ts packages/platform-node/test/adapters/node-request.spec.ts`
- `npx oxlint packages/platform-node/adapters/node-request.ts packages/platform-node/test/adapters/node-request.spec.ts`
- `npx tsc --noEmit -p packages/platform-node/tsconfig.json`
- `npx vitest run packages/platform-node --reporter=dot` — 992 passed