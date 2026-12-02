## Summary
- Preserve falsy custom-adapter client IDs when deduplicating disconnect events.
- Add regression coverage for `0`, `''`, and `false`.

## Tests
- `npx prettier --check packages/websockets/web-sockets-controller.ts packages/websockets/test/web-sockets-controller.spec.ts`
- `npx oxlint packages/websockets/web-sockets-controller.ts packages/websockets/test/web-sockets-controller.spec.ts`
- `npx tsc --noEmit -p packages/websockets/tsconfig.json`
- `npx vitest run packages/websockets --reporter=dot` — 252 passed