import assert from 'node:assert/strict';
import { test } from 'vitest';
import report from './report-pr-main.cjs';

const repo = { owner: 'example', repo: 'italy' };
const sha = 'a'.repeat(40);
const pull = {
  number: 42,
  created_at: '2026-12-09T10:00:00Z',
  merged_at: '2026-12-09T10:03:00Z',
  merge_commit_sha: sha,
  head: { ref: 'feature' },
  base: { ref: 'main', repo: { full_name: 'example/italy' } },
};

async function execute(deployResult, deployRerun = false, skip = false) {
  const summaries = [];
  const warnings = [];
  const github = {
    async paginate(path, input) {
      if (path.endsWith('/pulls')) return [pull];
      assert.match(path, /\/jobs$/);
      const verify = {
        name: 'verify',
        steps: skip
          ? [{ name: 'No release inputs changed', conclusion: 'success' }]
          : [],
        conclusion: 'success',
        completed_at: '2026-12-09T10:06:00Z',
      };
      const deploy = {
        name: 'deploy-pages',
        conclusion: deployResult,
        completed_at: '2026-12-09T10:07:00Z',
      };
      if (!deployRerun) return [verify, deploy];
      if (input.attempt_number === 2) return [deploy];
      return [verify, { ...deploy, conclusion: 'failure' }];
    },
  };
  await report({
    github,
    context: {
      repo,
      payload: {
        workflow_run: {
          id: 1,
          run_attempt: deployRerun ? 2 : 1,
          head_sha: sha,
          head_branch: 'main',
          conclusion: deployResult === 'skipped' ? 'success' : deployResult,
        },
      },
    },
    core: {
      warning: (message) => warnings.push(message),
      summary: {
        addRaw(text) {
          summaries.push(text);
          return this;
        },
        async write() {},
      },
    },
    productionJobs: ['deploy-pages'],
  });
  return { summary: summaries.join('\n'), warnings };
}

test('reports separate CI and verified Pages timings from the PR opening', async () => {
  const { summary, warnings } = await execute('success');
  assert.match(summary, /CI before production.*6m 00s/);
  assert.match(summary, /Verified production.*7m 00s/);
  assert.deepEqual(warnings, []);
});

test('retains the green CI time when Pages verification fails', async () => {
  const { summary, warnings } = await execute('failure');
  assert.match(summary, /Production unavailable or unverified/);
  assert.match(summary, /CI before production: 6m 00s/);
  assert.equal(warnings.length, 1);
});

test('keeps the successful CI from an earlier attempt after retrying only Pages', async () => {
  const { summary, warnings } = await execute('success', true);
  assert.match(summary, /CI before production.*6m 00s/);
  assert.match(summary, /Verified production.*7m 00s/);
  assert.deepEqual(warnings, []);
});

test('only an explicitly skipped Pages job is exempt', async () => {
  assert.equal((await execute('skipped')).warnings.length, 1);
  const result = await execute('skipped', false, true);
  assert.match(result.summary, /No release inputs changed/);
  assert.equal(result.warnings.length, 0);
});
