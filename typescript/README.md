# TypeScript AI Methods Playground

This is a TypeScript port of the AI playground.

## Prerequisites

- Node.js
- TypeScript compiler (`tsc`)

This project is configured to work with older Node runtimes by using a local TypeScript `4.1.6` compiler.

## Run

From the `typescript` directory:

```bash
rm -rf node_modules package-lock.json
npm install
npm run build
npm run list
npm run all
node dist/ai_playground.js self_attention
node dist/ai_playground.js robotics_stack
node dist/ai_playground.js ai_security_path
node dist/ai_playground.js secure_rag_demo prompt_injection_lab
```

## Notes

- The demo keys match the C++ and Python versions.
- This port is CLI-oriented so it stays directly comparable to the other language versions.
- A future browser/UI version can be built on top of this logic.
- If you upgrade Node later, you can also upgrade TypeScript. The current setup is pinned for compatibility.
