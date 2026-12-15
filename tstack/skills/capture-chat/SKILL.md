---
name: capture-chat
description: Read chats into one card. Never post.
---

# capture-chat
Why this exists: A chat read must become one local card, and it must not become a post, a payment, or a new server.

1. Run `bin/capture-sweep check-allows`.
   Why: That command reads the allow list before any chat read.
2. If `bin/capture-sweep check-allows` exits 2, stop.
   Why: Exit 2 means the allow check failed, so a later read would skip the list.

Warning: Do not invent a tool name, install a server, or ask for keys. This repo has no chat client.
3. Read `connectors/chat.allow`.
   Why: That file names the only chat reads you may call.
4. Call a connected read only when its name is in `connectors/chat.allow`.
   Why: A name off that list is not a permitted read.
5. Write one local record in the card shape from `references/cards.md`.
   Why: One shape lets the later sweep read every card the same way.
6. Run `bin/capture-sweep emit` on that record.
   Why: Emit is the command that turns the record into a card.

Warning: Do not copy a chat body into `ask`.
7. If the record is already one clean sentence, put that sentence in `ask`.
   Why: A clean sentence is safe to hand on.
8. If the record is not one clean sentence, put `A chat needs a look.` in `ask`.
   Why: That fixed sentence asks for a look and does not copy the chat.

Warning: Do not post, send, pay, or sign.
9. If the card kind is `money`, `send`, or `sign`, stop this connector.
   Why: This connector must not post, send, pay, or sign.
10. Load **si**.
    Why: Those three kinds belong to the SI workflow.

Done when:

- `bin/capture-sweep check-allows` did not exit 2, or you stopped at step 2.
- The record matches `references/cards.md`, and `ask` is one clean sentence or `A chat needs a look.`
- You did not post, send, pay, or sign.
