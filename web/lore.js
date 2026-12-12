'use strict';

// Discard the legacy browser copy without reading its value.
try { localStorage.removeItem('hapa_lore_dev_token_v1'); } catch { /* storage disabled */ }

const loreRequest = createLoreSession();
const byId = id => document.getElementById(id);
const views = {
    timeline: ['Chronicle Timeline', ''],
    wisdom: ['Nuggets of Wisdom', 'WISDOM_NUGGET'],
    canon: ['Authoritative Canon', 'CANON_ENTRY'],
};
let view = 'timeline';
let revision = 0;

function element(tag, text) {
    const el = document.createElement(tag);
    el.textContent = text;
    return el;
}

function openEntry(entry) {
    byId('overlay-type').textContent = entry.type;
    byId('overlay-date').textContent = new Date(entry.date_utc).toLocaleString();
    const body = byId('overlay-content');
    body.replaceChildren(element('h1', entry.title));
    for (const line of entry.content.split('\n')) {
        if (line.startsWith('# ')) body.append(element('h1', line.slice(2)));
        else if (line.startsWith('## ')) body.append(element('h2', line.slice(3)));
        else if (line.startsWith('- ')) body.append(element('li', line.slice(2)));
        else body.append(element('p', line));
    }
    byId('entry-overlay').classList.remove('hidden');
}

function renderFeed(entries) {
    const feed = byId('lore-feed');
    feed.replaceChildren();
    if (!entries.length) feed.textContent = 'No entries found.';
    for (const entry of entries) {
        const card = element('button', '');
        card.className = 'lore-card glass-panel';
        card.append(element('small', entry.type + ' · ' + new Date(entry.date_utc).toLocaleDateString()),
            element('strong', entry.title),
            element('span', entry.content.replace(/#.*$/gm, '').trim()),
            element('small', entry.tags.map(tag => '#' + tag).join(' ')));
        card.addEventListener('click', () => openEntry(entry));
        feed.append(card);
    }
    byId('stat-total').textContent = entries.length;
    byId('stat-daily').textContent = entries.filter(e => e.type === 'DAILY_PROGRESS').length;
    byId('stat-wisdom').textContent = entries.filter(e => e.type === 'WISDOM_NUGGET').length;
}

async function refreshLore() {
    const current = ++revision;
    const [, type] = views[view];
    const search = byId('lore-search').value.toLowerCase();
    byId('lore-feed').textContent = 'Querying the archive…';
    try {
        const response = await loreRequest('/ui/lore/search?limit=50' + (type ? '&type=' + type : ''));
        if (!response.ok) throw new Error('Archive unavailable');
        const entries = await response.json();
        if (current !== revision) return;
        renderFeed(entries.filter(entry => [entry.title, entry.content, ...entry.tags]
            .some(text => text.toLowerCase().includes(search))));
        byId('connection-status').textContent = 'CONNECTED';
        byId('connect-btn').textContent = 'REFRESH';
    } catch {
        if (current !== revision) return;
        byId('connection-status').textContent = 'DISCONNECTED';
        byId('connect-btn').textContent = 'RETRY';
        byId('lore-feed').textContent = 'Open Lore Forge on its local loopback address with cookies enabled, then retry.';
        for (const stat of ['stat-total', 'stat-daily', 'stat-wisdom']) byId(stat).textContent = '—';
    }
}

async function submitLore() {
    const submit = byId('submit-lore');
    if (submit.disabled) return;
    const payload = {
        type: byId('record-type').value,
        title: byId('record-title').value,
        content: byId('record-content').value,
        author: 'human',
        tags: [],
    };
    if (!payload.title.trim() || !payload.content.trim()) {
        byId('record-status').textContent = 'Enter a title and content.';
        return;
    }
    submit.disabled = true;
    byId('record-status').textContent = 'Recording…';
    try {
        const response = await loreRequest('/ui/lore', payload);
        if (!response.ok) throw new Error('Save unconfirmed');
        byId('record-status').textContent = '';
        byId('record-modal').classList.add('hidden');
        byId('record-title').value = '';
        byId('record-content').value = '';
        refreshLore();
    } catch {
        byId('record-status').textContent = 'Save unconfirmed. Your draft is here. Check the timeline before submitting again.';
    } finally {
        submit.disabled = false;
    }
}

for (const tab of document.querySelectorAll('[data-view]')) {
    tab.addEventListener('click', () => {
        view = tab.dataset.view;
        byId('view-title').textContent = views[view][0];
        for (const button of document.querySelectorAll('[data-view]')) {
            button.setAttribute('aria-pressed', String(button === tab));
        }
        refreshLore();
    });
}
byId('new-lore').addEventListener('click', () => byId('record-modal').classList.remove('hidden'));
byId('cancel-lore').addEventListener('click', () => byId('record-modal').classList.add('hidden'));
byId('close-entry').addEventListener('click', () => byId('entry-overlay').classList.add('hidden'));
byId('submit-lore').addEventListener('click', submitLore);
byId('connect-btn').addEventListener('click', refreshLore);
byId('lore-search').addEventListener('keydown', event => {
    if (event.key === 'Enter') refreshLore();
});
refreshLore();
