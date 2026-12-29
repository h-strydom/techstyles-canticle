/* The little of Node that a test uses to start the core. */
declare module "node:child_process" {
  export function spawn(
    command: string,
    given: string[],
    options: { stdio: ["pipe", "pipe", "inherit"] },
  ): {
    stdin: { write: (text: string) => void; end: () => void };
    stdout: { setEncoding: (encoding: "utf8") => void; on: (event: "data", take: (text: string) => void) => void };
  };
}
