When the response has already been sent, the default render callback no longer calls self.send(str), preventing an uncaught ERR_HTTP_HEADERS_SENT crash.
