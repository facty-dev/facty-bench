## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)


## PR Type
What kind of change does this PR introduce?

- [x] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:


## What is the current behavior?

Issue Number: N/A

Follow-up to #17819, suggested in review there

In CommonJS build class that comes through circular file import is still `undefined` when `@Module()` reads it. Usual case is barrel file loaded before module, for example by spec that imports service first:

```ts
// services/index.ts
export * from './cats.service';

// services/cats.service.ts
import { CATS_TOKEN } from '../app.module';

// app.module.ts
import { CatsService } from './services';

@Module({ providers: [CatsService] })
export class AppModule {}
```

```
CircularDependencyException: A circular dependency has been detected inside AppModule. Please, make sure that each side of a bidirectional relationships are decorated with "forwardRef()". ...
```

Same for `controllers` and `exports`. Message points to `forwardRef()`, wich is not resolved for provider and controller entries, and doesn't say which array or index. For `imports` this case already gets `UndefinedModuleException` with index and causes


## What is the new behavior?

`DependenciesScanner` checks these arrays for `undefined` before inserting entries and throws `UndefinedModuleEntryException`, same shape as `UNDEFINED_MODULE_MESSAGE`:

```
Nest cannot create the AppModule instance.
The provider at index [0] of the AppModule "providers" array is undefined.

Potential causes:
- A circular import between files, often through a barrel file (index.ts). Read more: https://docs.nestjs.com/fundamentals/circular-dependency
- The provider at index [0] is of type "undefined". Check your import statements and the type of the provider.
```

`null` keeps old error, as in `imports` where `null` has its own one

New cases in `scanner.spec.ts`, one per array, fail on master and pass with fix. Message is asserted verbatim in `messages.spec.ts`. Unit 4880 passed


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

All three paths throw on master already, only exception class and text change


## Other information
