# Rust

### RS-1

`cargo fmt` formats all Rust. Clippy runs with its default and `pedantic` groups, and warnings fail. `dbg!`, `todo!` and `unimplemented!` are refused.

- Source: [clippy](https://doc.rust-lang.org/clippy/). It warns that `pedantic` is strict and sometimes wrong. [CHK-4](checks.md#chk-4) covers those cases.
- Mark: our own judgement
- Check: locked (`languages`)

### RS-2

`unsafe` is forbidden. A crate that cannot work without it needs a decision record, and explains each `unsafe` block.

- Source: [rustc lint levels](https://doc.rust-lang.org/rustc/lints/levels.html) for the method
- Mark: our own judgement
- Check: locked (`languages`)

### RS-3

Return errors as `Result`. Outside tests, `unwrap` is refused. `expect` is allowed when its text says why it cannot fail.

- Source: [The Rust Book, to panic or not](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html)
- Mark: common practice
- Check: locked (`languages`)
