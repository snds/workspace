export const meta = {
  name: 'undrawn-finish',
  description: 'Finish the undrawn-area design: the five critics the usage limit stopped, then revise all four briefs against their critics and the cross-app decisions',
  phases: [
    { title: 'Critique', detail: 'Warpcore product; Lockdown system and product; Synapse system and product' },
    { title: 'Revise', detail: 'one designer-reviser per app' },
  ],
}

const SP = '/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad'
const SPEC = '/home/user/workspace/07-projects/29-unicron/impl-2026-11'

const APPS = [
  { key: 'vale', name: 'Vale', repo: '/home/user/Vale', proj: '24-vale', what: 'a mail client with calendar, contacts and notes',
    hints: 'The discovery found the Figma frames cover about a third of the product. Undrawn areas include at least: the other mail lanes and folder views, threads and conversation view details, the full compose experience (recipient field with chips and suggestions, attachments, rich text, drafts, send later, undo send), search filters and results beyond what is drawn, the time-grid and month calendar views, event create and edit with date and time pickers, invitations, contacts detail and edit, notes (rich notes, sketches, scans, checklists beyond the drawn frame), every settings section (the repo has about ten; ADR-0075 made Settings a page with sections listed by name), accounts and sign-in, onboarding and first run, the command menu, keyboard shortcuts list, notifications, offline and sync states, updates. Verify this list against the code; it is a starting point, not the inventory.' },
  { key: 'warpcore', name: 'Warpcore', repo: '/home/user/warpcore', proj: '32-warpcore', what: 'an agent task runner and chat workspace',
    hints: 'Undrawn areas include at least: task questions (allow, deny, reply, the 30-minute timer), the plan review before a task starts, the repo and branch fields of a new task, the monitor hold and the gaming mark, the workspace context chip, the Work partition, the canvas and note editor with comments, HTML artifacts inside replies, the Files tab of the context panel, an honest Environments tab, model providers (connect, edit, remove, restore, sign in), download sources, appearance, updates and the new-version banner, offline and sign-in-expired states, pin and archive in the chat list, a streaming reply, tablet, landscape and fold layouts (the app is tested at 15 form factors), a desktop way into Search and a phone way into Spend. Verify against the code.' },
  { key: 'lockdown', name: 'Lockdown', repo: '/home/user/lockdown', proj: '28-lockdown', what: 'a password manager (desktop app, web vault, browser extension)',
    hints: 'This is a security product: the rules in the app spec ("Rules that constrain the build") bind every design; secrets, codes and approvals are drawn only with Unicron\'s security components. Undrawn areas include at least: Sharing, Devices, Recovery (kit, emergency access), Status, the smart views (Favourites, Wi-Fi, Contacts, Expiring, Needs attention, Archived, Deleted), folders and tags, the persona select, the backup line and restart row, Lock, import and export (the wizard), the generator, the forms for all of about 17 item kinds and their variants and custom templates, item history, attachments, passkeys management, sessions, the approvals settings, first run and onboarding (the project folder has a first-run plan), unlock variants and error states (wrong password, expired request, sync and network errors), the web vault\'s reduced feature set, and the whole browser extension (popup and in-page frames), which has no design at all. Verify against the code.' },
  { key: 'synapse', name: 'Synapse', repo: '/home/user/synapse', proj: '26-synapse', what: 'an agent-harness and workspace desktop app',
    hints: 'The discovery found the Figma frames are a new information architecture that leaves out much of today\'s app. Undrawn areas include at least: Projects and their work sections and timeline, Graph, History, Import / Merge / Create, the Library editor, sessions and session checks, changes and reviews beyond the one drawn review, the eleven Settings sections, the tray, access and identity prompts, first run. Two files of Sean\'s feedback on the current app are in the project folder (app-feedback-2026-10-28.md and app-feedback-2026-11-07.md); the app spec lists which items stay open (for example f-panel-overlay, f-sidebar-collapse, f-hovercard). Your designs must answer the open ones. Verify the inventory against the code.' },
]


const FINDINGS = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['must-fix', 'should-fix', 'note'] },
          where: { type: 'string' },
          problem: { type: 'string' },
          evidence: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'where', 'problem', 'evidence', 'fix'],
      },
    },
  },
  required: ['summary', 'findings'],
}

function criticPre(a) {
  return [
    'You are an independent design critic. A designer agent just wrote design briefs for every area of the app "' + a.name + '" (' + a.what + ') that Sean Sands\' Figma redesign did not draw: ' + SPEC + '/app-' + a.key + '-undrawn.md. Build agents will implement these briefs as written, and Sean (a principal design-systems designer, away now) will review the result. Find what is wrong, missing, inconsistent or under-specified, with evidence. Do not edit the brief or any code.',
    'BEFORE CRITIQUING: read /home/user/workspace/01-frameworks/00-README.md, find framework 06 (the QA pre-output gate) and follow it; it is required for critique work in this workspace.',
    'The standard: Sean\'s decisions (/home/user/workspace/07-projects/29-unicron/design-direction-2026-11.md), the cross-app decisions (' + SPEC + '/cross-app-decisions.md: one answer for the same job in all four apps; a brief that differs from it is a finding), the merged Unicron parts (' + SPEC + '/unicron-contract.md section 5.1b), the rules (' + SPEC + '/rules.md), the app rules (' + SPEC + '/apps-contract.md), the components that will exist (' + SPEC + '/unicron-contract.md sections 5 and 6), the app\'s discovery spec (' + SPEC + '/app-' + a.key + '.md) with the Figma screenshots it lists (look at them: ' + SP + '/shots/' + a.key + '/), and the code in ' + a.repo + ' (read-only).',
    'Report only what you verified. must-fix = a brief that breaks a rule, drops or strands a feature, invents data, cannot be built with the listed parts, or would make two builders build different things. should-fix = a real weakness. note = worth knowing. Each finding: where (the brief or section), the problem, the evidence (the rule, the file and line in the code, the screenshot), and the concrete fix.',
    '',
  ].join('\n')
}


function critics(a) {
  return [
    { lens: 'system', prompt: criticPre(a) + 'YOUR LENS: the design system and the rules. For each brief: does it use the same pattern as the drawn screens for the same job (open the Figma screenshots and compare)? Does every component it names exist in the contract with that variant, and is every missing part listed under "Unicron needs"? Does it keep one primary action per screen or layer, the selected-row rule, the live color only for live activity, at most one needs-you, content as the focal point, the type roles, the spacing scale and grouping ratio, the phone chrome rules (two bars at most at the bottom, the status strip slot, the scrolled behavior), the gesture safety rules, no glass? Is the phone layout really designed, or only "same as desktop but narrow"? Is the medium width covered? Are states (empty, loading, error) present for each? Where is it over-designed (more parts or words than the job needs)? Would it pass the self-check in rules.md section 12?' },
    { lens: 'product', prompt: criticPre(a) + 'YOUR LENS: the product and the people who use it. First build your own list of every screen, dialog, menu, flow and feature in today\'s UI by reading the code independently (do not start from the brief\'s inventory). Then: is anything missing from the brief, dropped, or left with no way to reach it in the proposed navigation, on phone as well as desktop? Walk each flow from its entry to its end: does it complete, can the person undo or go back, what happens on error, offline, permission denied, an empty list, a very long list, very long text? Is every element backed by data the code has (name the field), or is something invented? Does a brief change a recorded product decision (ADR or D-number) without saying so? Are the words short and plain? Does it work with a keyboard and a screen reader, and for someone who is not Sean? For a security product, does any brief weaken a rule in the app spec? Is each brief precise enough to build without guessing?' },
  ]
}


const DONE_FILES = {
  vale: [SPEC + '/critique/vale-system.json', SPEC + '/critique/vale-product.json'],
  warpcore: [SPEC + '/critique/warpcore-system.json'],
  lockdown: [],
  synapse: [],
}
const NEED = { vale: [], warpcore: ['product'], lockdown: ['system', 'product'], synapse: ['system', 'product'] }

function revise(a, fresh) {
  return [
    'You are the product designer for the app "' + a.name + '" (' + a.what + '). Your briefs for every area Sean Sands\' Figma redesign did not draw are in ' + SPEC + '/app-' + a.key + '-undrawn.md (a first draft). Independent critics reviewed them, and a cross-app critic compared the four apps; the orchestrator then settled the cross-app conflicts. Revise the briefs. Sean is away; finish autonomously. You change only that one file (and you may add your critics\' JSON to ' + SPEC + '/critique/ as ' + a.key + '-<lens>.json if it is given inline below).',
    'READ FIRST: ' + SPEC + '/cross-app-decisions.md (binding: where your brief differs, change the brief to match, and list each change); ' + SPEC + '/unicron-contract.md sections 5.1b and 6 (the parts that will exist; use their names); the brief file; /home/user/workspace/07-projects/29-unicron/design-direction-2026-11.md; ' + SPEC + '/rules.md; ' + SPEC + '/apps-contract.md; ' + SPEC + '/app-' + a.key + '.md. The code is in ' + a.repo + ' (read-only). Also read the cross-app critic\'s findings in ' + SPEC + '/critique/cross-app.json: apply those that name ' + a.key + ' as they are settled in cross-app-decisions.md.',
    (DONE_FILES[a.key].length ? 'YOUR CRITICS\' FINDINGS are in: ' + DONE_FILES[a.key].join(', ') + '.' : ''),
    (fresh.length ? 'MORE CRITIC FINDINGS, inline (save each as ' + SPEC + '/critique/' + a.key + '-<lens>.json):\n' + JSON.stringify(fresh, null, 1) : ''),
    'For each finding: check it is real (open the code, the rule or the screenshot it cites). If real, fix the brief at its cause, not with a note. If not real, leave the brief and record why. Keep section 1 "Unicron needs" exact, using the part names of contract 5.1b; mark anything still missing from 5.1b as a new ask. Rewrite section 6 (questions for Sean) so it holds only what is still open, merged with the questions in cross-app-decisions.md that touch this app. Add a last section "Critique and what changed": each finding in one line with what you did. Keep the file in plain language and precise enough that two builders would build the same screen. If the file is very long, prefer tightening over adding.',
    'Final message: under 150 words: what changed most, new asks for Unicron beyond 5.1b, the questions for Sean.',
  ].filter(Boolean).join('\n')
}

const results = await pipeline(APPS,
  a => parallel(NEED[a.key].map(lens => () => {
    const c = critics(a).find(x => x.lens === lens)
    return agent(c.prompt, { label: 'critic:' + a.key + ':' + lens, phase: 'Critique', schema: FINDINGS }).then(v => (v ? { lens, ...v } : null))
  })).then(rs => rs.filter(Boolean)),
  (fresh, a) => agent(revise(a, fresh), { label: 'revise:' + a.key, phase: 'Revise' }).then(v => ({ app: a.key, critics: fresh.map(f => ({ lens: f.lens, summary: f.summary, n: f.findings.length })), report: v }))
)
return results
