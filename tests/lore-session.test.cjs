const { test } = require('node:test');
const assert = require('node:assert/strict');
const { createLoreSession } = require('../web/lore-session.js');

const start = '/ui/session';
const write = '/ui/lore';
const read = '/ui/lore/search';
const draft = { title: 'Synthetic draft' };
const expired = () => Response.json({
    detail: { code: 'lore_session_required', phase: 'pre_dispatch' }
}, { status: 401 });

function simulate(...outcomes) {
    const calls = [];
    const request = createLoreSession(async (path, options) => {
        calls.push({ path, options });
        const result = outcomes.shift();
        if (result instanceof Error) throw result;
        if (typeof result === 'number') return new Response(null, { status: result });
        assert.ok(result, 'unexpected extra request');
        return result;
    });
    return { calls, request };
}

test('starts once, coalesces simultaneous expiry and retries each rejected request once', async () => {
    const { calls, request } = simulate(204, expired(), expired(), 204, 200, 200);
    const responses = await Promise.all([request(write, draft), request(read)]);
    assert.deepEqual(responses.map(r => r.status), [200, 200]);
    assert.equal(calls[0].path, start);
    for (const path of [start, read, write]) {
        assert.equal(calls.filter(c => c.path === path).length, 2);
    }
    for (const { path, options } of calls) {
        assert.equal(options.mode, 'same-origin');
        assert.equal(options.credentials, 'same-origin');
        assert.equal(options.redirect, 'error');
        assert.equal(options.headers['X-Hapa-UI-Intent'], 'lore-forge');
        assert.equal(options.headers.Authorization, undefined);
        assert.equal(options.method, path === read ? 'GET' : 'POST');
        assert.equal(options.body, path === write ? JSON.stringify(draft) : undefined);
    }
});

test('no replay after untyped 401, wrong phase, policy rejection, server or transport failure', async () => {
    for (const failure of [401, 403, 500, 503, Response.json({
        detail: { code: 'lore_session_required', phase: 'unknown' }
    }, { status: 401 }), new Error('timeout')]) {
        const { calls, request } = simulate(204, failure);
        if (failure instanceof Error) await assert.rejects(request(write, draft), /timeout/);
        else assert.equal((await request(write, draft)).ok, false);
        assert.deepEqual(calls.map(c => c.path), [start, write]);
    }
});

test('stop after a second rejection or failed session establishment', async () => {
    const twice = simulate(204, expired(), 204, expired());
    assert.equal((await twice.request(write, draft)).status, 401);
    assert.deepEqual(twice.calls.map(c => c.path), [start, write, start, write]);
    const denied = simulate(403);
    await assert.rejects(denied.request(write, draft), /session unavailable/);
    assert.deepEqual(denied.calls.map(c => c.path), [start]);
});
