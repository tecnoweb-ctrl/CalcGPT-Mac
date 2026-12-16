# Architecture and protocol

The calculator is a text terminal. `calculator/src/main.c` handles USB events,
the editor, menus and paged display. `calcgpt/connection.py` runs the Mac serial
loop, `memory.py` bounds conversational context, `api.py` calls the Responses API,
and `credentials.py` handles macOS Keychain. `cli.py` joins these pieces.

## Wire format

Each frame is printable ASCII followed by LF. Incoming CRLF is accepted.

| Direction | Frame | Purpose |
| --- | --- | --- |
| Calculator → Mac | `H\n` | Hello |
| Mac → calculator | `R\n` | Ready |
| Calculator → Mac | `Q:<text>\n` | Question, 1–240 printable characters |
| Mac → calculator | `A:<text>\n` | Answer, up to 1440 characters |
| Mac → calculator | `E:<text>\n` | Displayable error, same bound |

Both parsers tolerate fragmented/coalesced USB packets, bound their buffers,
and recover at the next LF after invalid/overlong data. Writes may be partial;
the host sends at most 64 bytes per write attempt. Host serial settings are
9600 baud, 0.25-second reads and 8-second write timeout. CDC is USB transport;
the nominal baud value is part of the virtual serial configuration.

Host discovery defaults to srldrvce's CDC descriptor **16c0:05e1** and a TI CE
product name. That pair is shared, so IDs alone do not establish device identity.
An explicit port selection bypasses metadata filtering. Once connected, the
process pins the reported serial number, or the port when no serial is available.
This reduces accidental sharing between devices; it is not cryptographic authentication.

Disconnecting resets the transport parser. No incomplete question or response
is replayed. A question already sent to the API may finish after USB disconnects
and can still cost tokens. Its completed exchange may remain in RAM even when
the response could not be delivered. Use `NEW CHAT` to clear that history.

The API endpoint is fixed to HTTPS at `api.openai.com`. Redirects are rejected,
raw error bodies and credentials are not logged, and requests are not retried
automatically. Responses are plain display text, never executable instructions.

Reference: [CE CDC descriptor source](https://github.com/CE-Programming/toolchain/blob/master/src/srldrvce/srldrvce.s)
and [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create).
