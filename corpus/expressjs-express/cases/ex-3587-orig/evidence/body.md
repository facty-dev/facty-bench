... so that it may refer to the other handlers via `this`. This is useful for cases where you want to delegate the `default` behavior to one of the other registered handlers, e.g.:

```js
app.get('/:item', (req, res) => res.format({
  json() { res.send(req.item) }
, text() { res.send(req.item.toString()) }
, xml()  { res.send(req.item.toXML()) }
, default() { this.json() }
}))
```

Without this, I have to pre-declare the default `json` handler separately, making it inconsistent with how the non-default handlers are declared and making the overall code more complex:

```js
app.get('/:item', (req, res) => {
  function sendJSON() { res.send(req.item) }
  res.format({
    json: sendJSON
  , text() { res.send(req.item.toString()) }
  , xml()  { res.send(req.item.toXML()) }
  , default: sendJSON
  })
})
```

The regular (non-`default`) handlers are already called with the `obj` as their context, so this would match their behavior too.