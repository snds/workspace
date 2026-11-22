export const meta = {
  name: 'u2-deferred',
  description: 'Round 2 runs as separate workflows (u2-build-a, b, c, then u2-post) for more parallel agents',
  phases: [],
}
return { deferred: true, note: 'Round 2 runs in u2-build-a.js, u2-build-b.js, u2-build-c.js and u2-post.js' }
