/* Raid sheets, live: the design board (board.js) made real.
   - Sheets are saved on the server (/sheets/api), owned by the signed-in raid leader, with short share links.
   - Templates and saved raiders stay in this browser for now.
   - Only Chillhowl is open; the other bosses show "Soon".
   - A share link (/sheets/<id>) opens the raider view for anyone; the owner gets the leader view and edits. */
(function () {
  'use strict';
  var h = React.createElement;
  var OPEN = new Set(['chillhowl']);
  var API = '/sheets/api';
  var ME = null;
  // Which way this browser last signed in (Discord for the guild, else Patreon), so the log-in buttons offer that one.
  function via() { try { return localStorage.getItem('wfg-via') || ''; } catch (e) { return ''; } }
  function loginHref(r) { return (via() === 'discord' ? '/sheets/auth/discord/login?r=' : '/sheets/auth/login?r=') + encodeURIComponent(r || '/sheets/'); }

  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* full or blocked: keep going */ } }
  };
  function keyFor(id) { var all = store.get('wfg-sheets-keys', {}) || {}; return all[id] || null; }
  function saveKey(id, k) { var all = store.get('wfg-sheets-keys', {}) || {}; all[id] = k; store.set('wfg-sheets-keys', all); }

  async function api(method, path, body, key) {
    var headers = {};
    if (body) headers['content-type'] = 'application/json';
    if (key) headers['x-edit-key'] = key;
    var r = await fetch(API + path, { method: method, headers: headers, body: body ? JSON.stringify(body) : undefined, cache: 'no-store', credentials: 'same-origin' });
    var j = null;
    try { j = await r.json(); } catch (e) { j = null; }
    return { ok: r.ok, status: r.status, json: j };
  }

  var canEdit = function () { return !!(ME && ME.user && ME.user.editor); };
  var pick = function (o, keep) { var out = {}; for (var k in o || {}) if (keep(k)) out[k] = o[k]; return out; };
  var openBoss = function (k) { return OPEN.has(k) || k === 'raid'; };
  function blankRows() { var out = []; for (var i = 0; i < 10; i++) out.push({ id: 'r' + Math.random().toString(36).slice(2, 8), n: '', c: '', s: '' }); return out; }
  function rowsOf(d) { return (d && d.roster || []).map(function (r) { return { id: String(r.id), n: String(r.n || ''), c: r.c || '', s: r.s || '' }; }); }
  var OLD_NOTES = {"p_raid_1": "Most auras and totems reach the whole raid within 30 yards. Devotion, Concentration, Mana Spring and Blood Pact reach only their own group. Five at most per group.", "p_raid_2": "On everyone before the first pull.", "p_raid_8": "On the boss all fight. A debuff nobody in the raid can cast is left off.", "p_raid_3": "MT1 takes the boss on every pull unless a boss says otherwise. MT2 takes over on swaps and picks up adds.", "p_raid_5": "Right away, unless a boss says otherwise.", "p_raid_6": "When mana runs low, about once a long fight.", "p_raid_7": "On a healer before each pull.", "p_chillhowl_1": "Tank 1 faces him away and moves him 30 to 50 yards after each Smash.", "p_chillhowl_3": "Up all fight.", "p_tangleclaw_1": "Holds him in place. Cooldowns while the Wind Totem is up.", "p_tangleclaw_2": "Ranged break a trapped healer’s bubble; melee stay on the totem. Totems take single-target damage only.", "p_amethrax_2": "Taunt after each one. Melee stay behind him.", "p_khalith_1": "Holds Arrax where she stands.", "p_khalith_2": "A 2 second cast about every 15 seconds: a shield or cooldown for every one.", "p_khalith_3": "Hamstring, Crippling Poison, Frost Shock or Wing Clip. Never let it drop.", "p_khalith_4": "Dispel it fast.", "p_well_2": "Everyone at full health when it lands.", "p_well_3": "Clear it at about 18 stacks in a fel puddle, sooner if healers can’t keep up. One carrier per puddle.", "p_dellynar_2": "At least 3 on each side: three in the Orb’s way is enough. Ranged stay a few yards out so a tank can run through.", "p_ravus_1": "Each on its own platform, at least 40 yards apart.", "p_ravus_2": "Each group’s debuffs all go on one boss, and each group only takes its own boss’s Passion Nova.", "p_ravus_5": "One healer on each tank for this fight, in place of the raid-wide tank healer.", "p_ravus_3": "Out of both novas, in range of both tanks. Top off both tanks before 0:25.", "p_sonya_2": "A resisted Shadow Strike does nothing at all.", "p_umbrinoth_2": "Rain of Chaos is more than half the damage.", "p_umbrinoth_3": "Doom right away: it often lands on the tank. Chaos only once the carrier is at their spot on the wall."};
  function quietNotes(x) {   // Dec 20: old default notes on preset cards become the new, shorter default
    var D0 = DEFAULT_CUSTOM();
    for (var b in x) (x[b] || []).forEach(function (c) {
      if (!c || !c.preset || OLD_NOTES[c.id] === undefined || c.note !== OLD_NOTES[c.id]) return;
      var d = (D0[b] || []).find(function (y) { return y.id === c.id; }); c.note = d ? (d.note || '') : '';
    });
    return x;
  }
  function tipDue() {   // Raiders tooltip: first visit, or back after 30+ days
    var now = Date.now(), seen = store.get('wfg-sheets-seen', 0) || 0, done = store.get('wfg-sheets-tip', 0) || 0;
    store.set('wfg-sheets-seen', now);
    return !done || (!!seen && now - seen > 30 * 864e5);
  }
  function mergeCustom(c) { return quietNotes(Object.assign(DEFAULT_CUSTOM(), pick(c, openBoss))); }
  function mergeDiag(d) {   // saved steps with old 'what to do' lines get them as a note card on the map
    var x = Object.assign(DEFAULT_DIAG(), pick(d, openBoss));
    if (typeof noteSteps === 'function') for (var k in x) x[k] = noteSteps(x[k]);
    return x;
  }
  function nameFor(iso) { var dd = dayOf(iso); return 'Barrow Deeps' + (dd ? ', ' + dd.wd + ' ' + dd.mon + ' ' + dd.day : ''); }
  function metaOf(r) {
    var iso = r.iso && dayOf(r.iso) ? r.iso : TODAY, dd = dayOf(iso);
    return { id: r.id, ord: Number(iso.replace(/-/g, '')) * 100000 + Math.floor((r.updated || 0) / 1000) % 100000, name: r.name || 'Raid sheet', date: dd.label,
      wd: dd.wd, day: dd.day, mon: dd.mon, month: dd.month, iso: iso, tpl: r.tpl || null, from: r.from || 'WoW Tele Raids default', n: r.n || 0, read: '', up: iso >= TODAY, tonight: iso === TODAY };
  }
  function docOf(st, sh) {
    return { v: 2, name: sh.name, iso: sh.iso || TODAY, from: sh.from || '', tpl: sh.tpl || null,
      roster: st.rows.filter(function (r) { return r.n && r.n.trim(); }).map(function (r) { return { id: r.id, n: r.n.trim(), c: r.c || '', s: r.s || '' }; }),
      custom: pick(st.custom, openBoss), diag: pick(st.diag, openBoss), pos: pick(st.pos, openBoss), okd: st.okd || {} };
  }
  function meFromQuery(rows) {
    var q = new URLSearchParams(location.search).get('me');
    if (!q) return '';
    var r = rows.find(function (x) { return x.n.trim().toLowerCase() === q.trim().toLowerCase(); });
    return r ? r.id : '';
  }
  function copyText(t) { try { if (navigator.clipboard) return navigator.clipboard.writeText(t); } catch (e) { /* fall through */ } }
  window.SHEET_CHIPS = function (sh) { return sh.tonight ? [{ t: 'Tonight', dot: '#5fd39a' }] : []; };

  class LiveBoard extends window.Board {
    constructor(props) {
      super(props);
      this.localIds = new Set();
      this.ro = !canEdit();
      this.save = { state: 'saved', timer: 0, body: '', inflight: false, again: false };
      this.onTipHide = function () { store.set('wfg-sheets-tip', Date.now()); };
      Object.assign(this.state, {
        sheets: props.sheets || [], tpls: store.get('wfg-tpls', []) || [], saved: store.get('wfg-raiders', []) || [],
        curSheet: null, screen: props.open ? 'loading' : 'home', view: this.ro ? 'raider' : 'lead', boss: this.ro ? 'chillhowl' : 'raid', rows: blankRows(), me: '', tipRaiders: tipDue()
      });
      this.onPop = () => { var m = location.pathname.match(/^\/sheets\/([A-Za-z0-9]{5,12})\/?$/); if (m) this.load(m[1]); else this.goHome(true); };
      this.onLeave = e => { if (this.save.state === 'pending' || this.save.inflight) { this.flush(true); e.preventDefault(); e.returnValue = ''; } };
    }
    componentDidMount() {
      window.addEventListener('popstate', this.onPop);
      window.addEventListener('beforeunload', this.onLeave);
      if (this.props.open) this.load(this.props.open);
    }
    componentWillUnmount() { window.removeEventListener('popstate', this.onPop); window.removeEventListener('beforeunload', this.onLeave); }

    /* ---------- loading and opening ---------- */
    isServer(id) { return !!id && !this.localIds.has(id); }
    async fetchDoc(id) { var r = await api('GET', '/sheets/' + id); return r.ok && r.json ? r.json : null; }
    async load(id) {
      var j = await this.fetchDoc(id);
      if (!j) { this.setState({ screen: 'home', curSheet: null, toast: { t: 'That sheet isn\u2019t there any more.', kind: 'none' } }); history.replaceState(null, '', '/sheets/'); return; }
      this.openDoc(id, j.data || {}, !!j.mine);
    }
    openDoc(id, d, mine) {
      var rows = rowsOf(d), custom = mergeCustom(d.custom), diag = mergeDiag(d.diag);
      var meta = metaOf({ id: id, name: d.name, iso: d.iso, from: d.from, tpl: d.tpl, n: rows.length });
      var have = this.state.sheets.some(function (x) { return x.id === id; });
      var sheets = have ? this.state.sheets.map(function (x) { return x.id === id ? Object.assign({}, x, meta) : x; }) : this.state.sheets.concat([meta]);
      this.ro = !canEdit() || !(mine || keyFor(id));
      this.save = { state: 'saved', timer: 0, body: '', inflight: false, again: false, quietUntil: Date.now() + 1500 };
      var me = meFromQuery(rows);
      this.setState({ sheets: sheets, curSheet: id, rows: rows, diag: diag, pos: d.pos || {}, okd: d.okd || {}, view: this.ro ? 'raider' : 'lead', boss: this.ro ? 'chillhowl' : 'raid', me: me, step: 0 }, () => {
        this.applyRoster(rows, custom);
        if (!R.length && !this.ro) {   // a sheet saved with nobody on it opens on the roster screen, with its rows padded to ten
          var nid = this.state.nid || 1, cur = (this.state.rows || []).slice(); for (var i = 0; cur.length < 10; i++) cur.push({ id: 'new' + (nid + i), n: '', c: '', s: '' });
          this.setState({ screen: 'paste', entry: 'type', rows: cur, nid: nid + 10 });
        }
        this.save.body = JSON.stringify({ data: docOf(Object.assign({}, this.state, { custom: custom }), meta) });
      });
      if (location.pathname !== '/sheets/' + id) history.pushState(null, '', '/sheets/' + id + location.search);
    }
    openSheet(id) {
      if (!this.isServer(id)) return super.openSheet(id);
      this.setState({ hmenu: null, rename: null });
      this.load(id);
    }
    goHome(fromPop) {
      this.flush();
      if (!canEdit()) { location.href = '/sheets/'; return; }
      this.ro = !canEdit();
      this.setState({ screen: 'home', curSheet: null, view: this.ro ? 'raider' : 'lead', share: false, pop: null, cpop: null });
      if (!fromPop && location.pathname !== '/sheets/') history.pushState(null, '', '/sheets/');
    }

    /* ---------- new sheets ---------- */
    startNew(o) { var iso = TODAY; super.startNew(Object.assign({ iso: iso, name: nameFor(iso) }, o || {})); }
    async nfNext() {
      var st = this.state, f = st.newFlow;
      if (!f || !f.from || (f.from === 'tpl' && !f.tplId) || (f.from === 'copy' && !f.sheetId)) return;
      if (!canEdit()) { this.setState({ toast: { t: 'Log in to make a raid sheet.', kind: 'none' } }); return; }
      var rows = blankRows();
      var src = f.from === 'copy' ? st.sheets.find(function (x) { return x.id === f.sheetId; })
        : st.sheets.slice().sort(function (a, b) { return (b.ord || 0) - (a.ord || 0); })[0];
      if (src && this.isServer(src.id)) {
        var j = await this.fetchDoc(src.id);
        if (j && j.data) { rows = rowsOf(j.data).concat(blankRows()).slice(0, Math.max(10, rowsOf(j.data).length)); if (f.from === 'copy') src.snap = { custom: mergeCustom(j.data.custom), diag: mergeDiag(j.data.diag) }; }
      }
      this.setState({ rows: rows }, () => {
        var before = new Set(this.state.sheets.map(function (x) { return x.id; }));
        super.nfNext();
        this.setState({}, () => {
          var made = this.state.sheets.find(function (x) { return !before.has(x.id); });
          if (made) { this.localIds.add(made.id); this.ro = false; this.queueSave(true); }
        });
      });
    }

    /* ---------- saving ---------- */
    componentDidUpdate(prevProps, prevState) {
      if (super.componentDidUpdate) super.componentDidUpdate(prevProps, prevState);
      var st = this.state;
      if (!openBoss(st.boss)) { this.setState({ boss: 'chillhowl', step: 0 }); return; }
      if (st.tpls !== prevState.tpls) store.set('wfg-tpls', st.tpls);
      if (st.saved !== prevState.saved) store.set('wfg-raiders', st.saved);
      if (st.sheets !== prevState.sheets) this.syncList(prevState.sheets, st.sheets);
      if (this.ro || !st.curSheet || prevState.curSheet !== st.curSheet) return;
      var changed = ['rows', 'custom', 'diag', 'pos', 'okd'].some(function (k) { return st[k] !== prevState[k]; });
      var a = st.sheets.find(function (x) { return x.id === st.curSheet; }), b = prevState.sheets.find(function (x) { return x.id === st.curSheet; });
      if (changed || (a && b && (a.name !== b.name || a.iso !== b.iso))) this.queueSave();
    }
    queueSave(now) {
      if (this.save.quietUntil && Date.now() < this.save.quietUntil && !now) return;
      clearTimeout(this.save.timer);
      this.save.state = 'pending';
      this.save.timer = setTimeout(() => this.flush(), now ? 0 : 1200);
      this.forceUpdate();
    }
    async flush(leaving) {
      clearTimeout(this.save.timer);
      var st = this.state, id = st.curSheet, sh = st.sheets.find(function (x) { return x.id === id; });
      if (!id || !sh || this.ro) return;
      if (this.save.inflight) { this.save.again = true; return; }
      var body = { data: docOf(st, sh) }, text = JSON.stringify(body);
      if (text === this.save.body && this.isServer(id)) { this.save.state = 'saved'; this.forceUpdate(); return; }
      if (leaving && this.isServer(id)) {   // the page is closing: send it and hope
        try { fetch(API + '/sheets/' + id, { method: 'PUT', keepalive: true, headers: Object.assign({ 'content-type': 'application/json' }, keyFor(id) ? { 'x-edit-key': keyFor(id) } : {}), body: text }); } catch (e) { /* nothing more to do */ }
        return;
      }
      this.save.inflight = true; this.save.state = 'saving'; this.forceUpdate();
      var r;
      try { r = this.isServer(id) ? await api('PUT', '/sheets/' + id, body, keyFor(id)) : await api('POST', '/sheets', body); }
      catch (e) { r = { ok: false, status: 0 }; }
      this.save.inflight = false;
      if (r.ok) {
        this.save.body = text; this.save.state = 'saved';
        if (!this.isServer(id) && r.json && r.json.id) {
          var nid = r.json.id; saveKey(nid, r.json.key);
          this.setState({ curSheet: nid, sheets: this.state.sheets.map(function (x) { return x.id === id ? Object.assign({}, x, { id: nid }) : x; }) });
          history.replaceState(null, '', '/sheets/' + nid);
        }
      } else if (r.status === 401 || r.status === 403) {
        this.save.state = r.json && r.json.error === 'locked' ? 'locked' : 'login';
      } else if (r.status === 429) {
        this.save.state = 'error'; this.save.timer = setTimeout(() => this.flush(), 30000);
        if (r.json && r.json.error === 'busy_you') this.setState({ toast: { t: 'That\u2019s a lot of new sheets at once. Try again in a minute.', kind: 'none' } });
      } else {
        this.save.state = 'error'; this.save.timer = setTimeout(() => this.flush(), 8000);
      }
      this.forceUpdate();
      if (this.save.again) { this.save.again = false; this.flush(); }
    }
    async syncList(prev, next) {
      var ids = new Set(next.map(function (x) { return x.id; }));
      for (var i = 0; i < prev.length; i++) {
        var p = prev[i];
        if (!ids.has(p.id) && this.isServer(p.id)) {   // deleted from the home page
          api('DELETE', '/sheets/' + p.id, null, keyFor(p.id));
          continue;
        }
        var n = next.find(function (x) { return x.id === p.id; });
        if (n && n.id !== this.state.curSheet && this.isServer(n.id) && (n.name !== p.name || n.iso !== p.iso)) {   // renamed on the home page
          var j = await this.fetchDoc(n.id);
          if (j && j.data && j.mine) api('PUT', '/sheets/' + n.id, { data: Object.assign({}, j.data, { name: n.name, iso: n.iso }) }, keyFor(n.id));
        }
      }
    }

    /* ---------- what the page shows ---------- */
    renderVals() {
      var v = super.renderVals(), st = this.state, ro = this.ro, self = this;
      var noop = function () {};
      if (v.bosses) v.bosses = v.bosses.map(function (b, i) {
        var B = D.bosses[i];
        if (!B || OPEN.has(B.id)) return b;
        return Object.assign({}, b, { ok: false, warn: false, soon: true, col: '#7a7a7a', pick: function () { self.setState({ toast: { t: B.name + ' is coming soon. Chillhowl is ready to plan now.', kind: 'none' } }); } });
      });
      if ('readyText' in v) {
        var chill = D.bosses.find(function (b) { return b.id === 'chillhowl'; }), ok = !!(chill && this.status(chill).ok);
        v.readyText = v.readOnly ? '' : (ok ? 'Chillhowl is ready' : 'Chillhowl has open jobs');
        v.allReady = ok;
      }
      v.canToggle = !ro;
      v.pasteOn = false;
      if (ro) {
        v.toLead = noop;
        if (typeof v.roText === 'string') v.roText = RB[st.me] ? 'Your jobs are lit up. Everyone else\u2019s are dimmed.' : 'Pick your name on the right to light up your jobs.';
      }
      if (typeof v.toRaider === 'function') v.toRaider = function () { self.setState({ view: 'raider', me: st.me || (R[0] ? R[0].id : ''), pop: null, cpop: null, chooser: false, drag: null }); };
      if (typeof v.toHome === 'function') v.toHome = function () { self.goHome(); };

      var u = ME && ME.user, back = location.pathname;
      v.acctTitle = u ? 'Signed in as ' + u.name : 'Not signed in';
      v.acctText = u ? (u.editor ? 'Your sheets are saved to your account. Templates and saved raiders stay in this browser.' : 'This account can\u2019t make sheets yet.') : 'Raid leaders sign in to make and change sheets. Raiders don\u2019t need an account.';
      v.acctBtn = u ? 'Sign out' : (via() === 'discord' ? 'Log in with Discord' : 'Log in with Patreon');
      v.acctDo = function () { location.href = u ? '/sheets/auth/logout?r=' + encodeURIComponent(back) : loginHref(back); };

      var s = this.save.state;
      v.saveLbl = s === 'saving' ? 'Saving\u2026' : s === 'pending' ? 'Unsaved changes' : s === 'error' ? 'Couldn\u2019t save, retrying' : s === 'login' ? 'Signed out: log in to save' : s === 'locked' ? 'Read only' : 'Saved';

      var id = st.curSheet, live = this.isServer(id), link = 'raids.tayflix.fun/sheets/' + (live ? id : '');
      v.shareLink = live ? link : 'Saving\u2026';
      if (typeof v.disc === 'string') v.disc = v.disc.replace('raids.tayflix.fun/sheets/Xk7Lp2Q', link).replace(/@/g, '@\u200b');
      var wrapCopy = function (fn, text) { return function () { if (live) { copyText(text()); fn && fn(); } else self.setState({ toast: { t: 'One moment, the sheet is still saving.', kind: 'none' } }); }; };
      v.cpRaid = wrapCopy(v.cpRaid, function () { return 'https://' + link; });
      v.cpDisc = wrapCopy(v.cpDisc, function () { return v.disc; });
      v.cpNote = wrapCopy(v.cpNote, function () { return String(v.disc || '').replace(/\*\*|__/g, ''); });
      v.cpAll = wrapCopy(v.cpAll, function () { return R.map(function (p) { return p.n + ': https://' + link + '?me=' + encodeURIComponent(p.n); }).join('\n'); });
      if (typeof v.allLbl === 'string') v.allLbl = st.copied === 'all' ? 'Copied ' + R.length + ' links' : 'Copy all ' + R.length + ' links';
      return v;
    }
  }

  /* ---------- the page for people who can't make sheets ---------- */
  function Gate() {
    var u = ME && ME.user;
    var btn = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', minHeight: '46px', padding: '0 20px', borderRadius: '10px', background: '#e0c28a', color: '#1a1a1a', font: '700 16px/1 Inter, system-ui, sans-serif', textDecoration: 'none' };
    return h('div', { style: { minHeight: '100vh', background: '#0d0d0d', color: '#f2f2f2', fontFamily: 'Inter, system-ui, sans-serif' } },
      h('header', { style: { display: 'flex', alignItems: 'center', gap: '14px', height: '64px', padding: '0 28px', borderBottom: '1px solid rgba(255,255,255,.12)' } },
        h('a', { href: '/', style: { display: 'flex', alignItems: 'center', gap: '10px', color: '#f2f2f2', textDecoration: 'none', font: '900 18px/1 Inter, system-ui, sans-serif' } }, h('img', { src: '/img/logo.png', alt: '', width: 24, height: 24 }), 'WoW Tele Raids'),
        h('span', { 'aria-hidden': 'true', style: { width: '1px', height: '20px', background: 'rgba(255,255,255,.22)' } }),
        h('span', { style: { color: '#b3b3b3', font: '600 15px/1 Inter, system-ui, sans-serif' } }, 'Raid sheets')),
      h('main', { style: { maxWidth: '560px', margin: '0 auto', padding: '72px 28px' } },
        h('h1', { style: { margin: '0 0 12px', font: '700 34px/1.15 Inter, system-ui, sans-serif', letterSpacing: '-0.02em' } }, 'Plan the raid on one sheet'),
        h('p', { style: { margin: '0 0 28px', color: '#b3b3b3', font: '500 17px/1.55 Inter, system-ui, sans-serif' } },
          u ? 'You\u2019re signed in as ' + u.name + ', but this account can\u2019t make raid sheets yet. Raid sheets are for WoW Tele Raids patrons while we test them.'
            : via() === 'discord' ? 'You\u2019re signed out. Log in with Discord to get back to your raid sheets.'
            : 'Type in your raid and every boss\u2019s jobs fill in: tanks, healers, positions and calls. Share one link and each raider sees their own jobs. Making sheets is for WoW Tele Raids patrons while we test it.'),
        u ? h('a', { href: '/sheets/auth/logout?r=%2Fsheets%2F', style: btn }, 'Use another account')
          : via() === 'discord' ? h('div', { style: { display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '18px' } },
              h('a', { href: '/sheets/auth/discord/login?r=%2Fsheets%2F', style: Object.assign({}, btn, { background: '#5865f2', color: '#ffffff' }) }, 'Log in with Discord'),
              h('a', { href: '/sheets/auth/login?r=%2Fsheets%2F', style: { color: '#e0c28a', font: '600 15px/1 Inter, system-ui, sans-serif', textDecoration: 'none' } }, 'Log in with Patreon'))
          : h('a', { href: '/sheets/auth/login?r=%2Fsheets%2F', style: btn }, 'Log in with Patreon'),
        h('p', { style: { margin: '28px 0 0', color: '#8c8c8c', font: '500 15px/1.5 Inter, system-ui, sans-serif' } }, 'Got a link from your raid leader? Open it to see your jobs. You don\u2019t need an account.')));
  }

  (async function start() {
    var root = ReactDOM.createRoot(document.getElementById('app'));
    try { var r = await fetch(API + '/me', { cache: 'no-store', credentials: 'same-origin' }); if (r.ok) ME = await r.json(); } catch (e) { ME = null; }
    try { if (ME && ME.user) localStorage.setItem('wfg-via', ME.user.guild ? 'discord' : 'patreon'); } catch (e) { }
    var m = location.pathname.match(/^\/sheets\/([A-Za-z0-9]{5,12})\/?$/), open = m ? m[1] : null;
    if (!open && !canEdit()) { root.render(h(Gate)); return; }
    var sheets = [];
    if (canEdit()) { var l = await api('GET', '/mine'); if (l.ok && l.json && l.json.sheets) sheets = l.json.sheets.map(metaOf); }
    root.render(h(LiveBoard, { sheets: sheets, open: open }));
  })();
})();
