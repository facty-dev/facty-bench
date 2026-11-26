Closes #3143


### Will throw a `RangeError` if status code:

* is less than 100
* is greater than 999

This aligns with Node.js' behavior of throwing if given something outside that range

### Will throw a `TypeError` if status code is:

* Not an integer (string representation of integer included)

This is a choice we are making to limit the acceptable input.

### Use `res.status` internally when setting status codes

the PR also ensures we use `res.status` internally when setting status codes, to allow us to use the validation logic internally.


### Test changes

I cleaned up the tests to test acceptable range, and invalid codes, and removed the `iojs` logic as its not supported in v5.

### TODO:
- [x] Update the PR description to be specific to the actual changes in this PR, possibly reopen the PR since direction has changed
  - Notably, this PR currently throws on strings, redefines the valid range of codes to between 1xx and 9xx, throws on non-integer floats (e.g. `500.5`, but allows `500.00` bc it is the same to JS), throws a RangeError if we get a status code outside 1xx to 9xx range
- [x] Ensure the tests are accurate to these changes, and clean up the tests in here 
- [ ] Update the v5 docs to reflect said changes (separate PR to expressjs.com)

related: https://github.com/expressjs/discussions/issues/233