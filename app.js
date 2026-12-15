// Letters from Congress — letters published on members' own websites.
//
// One static page over a small index plus one file per member, fetched when
// that member is opened. Nothing is kept outside the URL, so every view is a
// link and the back button works:
//
//   ?view=members                 the members, ranked            (default)
//   ?member=<bioguide>            one member, their letters
//   ?member=<id>&as=list          the same, as a table
//   ?view=recipients              who Congress writes to
//   ?to=<name>                    one recipient
//   ?view=timeline                letters by year
//   ?year=<yyyy>                  one year
//   ?view=search&q=<text>         search
//   ?view=about                   method and caveats

// index.json sits beside the page in the repository; the per-member files and
// the thumbnails come from wherever it says they do. For a local checkout that
// is ./payload/, and for the published page an archive.org item, which serves
// Access-Control-Allow-Origin: * so the browser can read it directly. Same
// arrangement as internetarchivecanada/etd-viewer.
const INDEX_URL = './index.json';
let DATA_BASE = './payload/member/';
const WALL = 48;       // letters shown on a member page before "show more"
const CARDS = 60;      // member cards before "show more"
const ROWS = 150;      // table rows before "show more"

let INDEX, MEMBERS;
let byId = new Map();
const memberCache = new Map();
let SEARCH = null;            // the whole-corpus index, fetched on first search
let searchLoading = null;
let shown = 0;

// ------------------------------------------------------------------ helpers

const $ = (sel, root = document) => root.querySelector(sel);
const num = n => (n ?? 0).toLocaleString('en-US');

function el(tag, attrs = {}, ...kids) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'html') node.innerHTML = v;
    else if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  for (const kid of kids.flat()) {
    if (kid === null || kid === undefined || kid === false) continue;
    node.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return node;
}

// Letters are arrays; the column order comes from index.json so the page and
// the build cannot disagree about it.
const F = {};
const get = (row, field) => row[F[field]];

// The letter as the Wayback Machine serves it. `id_` asks for the original
// bytes rather than a rewritten page, which for a PDF is what you want.
// `key` is the letter's identity, not its address: it drops a cache-busting
// prefix the archive needs (#107), so `url` carries the observed address
// when it differs. Older payloads have no `url` column; they fall back.
// A letter that is a web page (it carries an excerpt, #1330) opens in the
// ordinary replay, so the archived page shows with its images and the Wayback
// Machine's own banner; `id_` would hand over the bare HTML.
const waybackUrl = row =>
  `https://web.archive.org/web/${get(row, 'timestamp')}${get(row, 'excerpt') ? '' : 'id_'}/${get(row, 'url') || get(row, 'key')}`;

const thumbUrl = row => {
  const digest = get(row, 'digest');
  // WebP: same quality setting as the JPEGs it replaced and 21% smaller,
  // which is the difference between fitting two thirds of the corpus inside
  // the 1 GB Pages ceiling and fitting all of it.
  return digest ? `${INDEX.thumb_base || './payload/thumbs/'}${digest}.webp` : null;
};

// A date the slug stated, versus one inferred from when Wayback saw the file.
// The difference matters enough to show: "by 12 Mar 2016" is not a letter date.
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function when(row, long = false) {
  const iso = get(row, 'date');
  const precision = get(row, 'precision');
  if (!iso) return '—';
  const [y, m, d] = iso.split('-');
  const month = MONTHS[Number(m) - 1] || '';
  // 'letterhead': the date the letter prints on itself (#186) -- a day, and
  // the best kind; without this it read as a capture, "in the archive by".
  if (precision === 'day' || precision === 'letterhead') {
    return long ? `${Number(d)} ${month} ${y}` : `${month} ${y}`;
  }
  if (precision === 'month') return `${month} ${y}`;
  // 'year': a date the letter does not print but its content fixes to a year,
  // marked approximate (an undated funding request names its fiscal year).
  if (precision === 'year') return `about ${y}`;
  return long ? `in the archive by ${Number(d)} ${month} ${y}` : `by ${month} ${y}`;
}

// #128: a hover title naming where a letter's date came from, matching the
// "How we know when a letter was sent" panel below. Not shown as its own
// column — the date's own wording ("by March 2016" for a capture, "about
// 2016" for a year) already hints at precision; this adds the source for
// whoever hovers or reads with a screen reader, without a new UI element.
function dateSource(row) {
  const precision = get(row, 'precision');
  if (!get(row, 'date')) return '';
  if (precision === 'letterhead') return "Date from the letter's own text";
  if (precision === 'scanned') return "Date from the PDF file itself, not the letter's text";
  if (precision === 'captured-by') return 'No date stated anywhere — shown by when the Wayback Machine first archived this file';
  if (precision === 'year') return "Date approximate, fixed by the letter's content rather than stated";
  return 'Date from the file name';
}

// Members carry a two-letter state code, so a filter matching only that found
// nothing for "california" — the obvious thing to type. Matching both.
const STATE_NAMES = {
  AL: 'Alabama', AK: 'Alaska', AZ: 'Arizona', AR: 'Arkansas', CA: 'California',
  CO: 'Colorado', CT: 'Connecticut', DE: 'Delaware', FL: 'Florida', GA: 'Georgia',
  HI: 'Hawaii', ID: 'Idaho', IL: 'Illinois', IN: 'Indiana', IA: 'Iowa',
  KS: 'Kansas', KY: 'Kentucky', LA: 'Louisiana', ME: 'Maine', MD: 'Maryland',
  MA: 'Massachusetts', MI: 'Michigan', MN: 'Minnesota', MS: 'Mississippi',
  MO: 'Missouri', MT: 'Montana', NE: 'Nebraska', NV: 'Nevada',
  NH: 'New Hampshire', NJ: 'New Jersey', NM: 'New Mexico', NY: 'New York',
  NC: 'North Carolina', ND: 'North Dakota', OH: 'Ohio', OK: 'Oklahoma',
  OR: 'Oregon', PA: 'Pennsylvania', RI: 'Rhode Island', SC: 'South Carolina',
  SD: 'South Dakota', TN: 'Tennessee', TX: 'Texas', UT: 'Utah', VT: 'Vermont',
  VA: 'Virginia', WA: 'Washington', WV: 'West Virginia', WI: 'Wisconsin',
  WY: 'Wyoming', DC: 'District of Columbia', PR: 'Puerto Rico', GU: 'Guam',
  VI: 'Virgin Islands', AS: 'American Samoa', MP: 'Northern Mariana Islands',
};

const stateName = code => STATE_NAMES[(code || '').toUpperCase()] || code || '';

function chamber(m) { return m.chamber === 'sen' ? 'Senate' : 'House'; }

// A member who left during the Congress carries `left`, the date their last
// term ended; everyone else is still sitting.
const service = m => `${m.since}–${m.left ? m.left.slice(0, 4) : 'present'}`;

// A departed member's site is usually gone or someone else's by now, so link
// the Wayback Machine's copy as of the day they left rather than the address.
// Better still, the last capture inside this Congress, from the build's
// Wayback lookup (#79): the site as it was while the member served in it.
const siteHref = m => (m.wayback && m.wayback.last) || (m.left
  ? `https://web.archive.org/web/${m.left.replaceAll('-', '')}/${m.site}`
  : m.site);
// The address to show: the whole of it, since an early member's host alone
// is just "www.house.gov".
// A roster can list two sites ("a | b"). Name the one the Wayback count is
// of, so "archived X on N days" is about X (#112); failing that, the first.
const siteName = m => {
  const site = (m.wayback && m.wayback.site) || (m.site || '').split('|')[0];
  return site.trim()
    ? site.trim().replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')
    : m.host;
};

// A member with no letters still had a website. Say what the Wayback Machine
// holds of it during this Congress (build_congress.py's wayback_record), and
// whether a harvest searched it, so an empty page reads as "looked, found
// none" or "not searched yet", never as a blank (#79). `first` and `last` are
// capture URLs, checked at build time to be on web.archive.org; `searched` is
// true only when a harvest queried the site's address.
const captureDay = url => {
  const d = (url.match(/\/web\/(\d{8})/) || [])[1];
  return d ? `${MONTHS[+d.slice(4, 6) - 1]} ${+d.slice(6, 8)}, ${d.slice(0, 4)}` : 'capture';
};
function archivedSite(m) {
  const wb = m.wayback;
  const name = siteName(m);
  const out = (url, text) => el('a', { href: url, target: '_blank', rel: 'noopener' }, text);
  if (!wb) {
    return m.site
      ? el('p', {}, 'Their website: ',
        el('a', { href: siteHref(m), target: '_blank', rel: 'noopener' }, name), '.')
      : el('p', {}, 'No website is recorded for this member in this Congress.');
  }
  if (!wb.days) {
    return el('p', {}, `The Wayback Machine holds no capture of ${name} from this Congress.`);
  }
  const captures = [];
  if (wb.first) captures.push(out(wb.first, `first capture, ${captureDay(wb.first)}`));
  if (wb.last && wb.last !== wb.first) {
    captures.push(' · ', out(wb.last, `last capture, ${captureDay(wb.last)}`));
  }
  return el('p', {},
    `The Wayback Machine archived ${name} on ${num(wb.days)} `
    + `${wb.days === 1 ? 'day' : 'days'} during this Congress. `
    + (wb.searched
      ? 'We searched everything it holds from the site for files named as letters. '
      : 'Its letters have not been searched yet: no harvest has reached this address. ')
    + 'See the archived site: ',
    ...captures, '.');
}

function partyClass(party) {
  const p = (party || '').toLowerCase();
  if (p.startsWith('democrat')) return 'b-dem';
  if (p.startsWith('republican')) return 'b-rep';
  return 'b-ind';
}

// #1615: a member's Wikidata item, when the corpus has one. Omitted
// entirely when it doesn't (data/vocabulary's own default) -- no
// placeholder is shown for a member without a confident match.
function wikidataUrl(m) {
  return m.wikidata ? `https://www.wikidata.org/wiki/${m.wikidata}` : null;
}

function wikidataLine(m) {
  return m.wikidata
    ? el('p', { class: 'wikidata' },
      'Wikidata: ',
      el('a', { href: wikidataUrl(m), target: '_blank', rel: 'noopener' }, m.wikidata))
    : null;
}

// #1785: a second chip naming what happened after a member left Congress --
// only the exceptional cases #1786's sweep records (a later office, or died
// in office), never a plain "Retired" label for the ordinary case of no
// further public role. Real text content either way, not a color alone, so
// it reads the same under a screen reader or with color vision deficiency;
// the citation (Wikidata or an official record) is in the title tooltip,
// same pattern as the "Left office" chip's own `Term ended ...` tooltip.
function postStatusChip(m) {
  if (m.postStatus === 'later') {
    return el('span', { class: 'chip', title: m.postSource || 'Later held another office' },
      `Later: ${m.postDetail || 'other office'}`);
  }
  if (m.postStatus === 'died') {
    return el('span', { class: 'chip', title: m.postSource || 'Died in office' },
      'Died in Office');
  }
  return null;
}

function memberBadges(m) {
  return [
    el('span', { class: `badge ${m.chamber === 'sen' ? 'b-sen' : 'b-hou'}` },
      chamber(m)),
    el('span', { class: `badge ${partyClass(m.party)}` },
      (m.party || '').slice(0, 11)),
    el('span', { class: 'state', title: stateName(m.state) },
      m.district != null && m.district !== '' ? `${m.state}-${m.district}` : m.state),
    m.left
      ? el('span', { class: 'chip', title: `Term ended ${m.left}` }, `Left office ${m.left.slice(0, 4)}`)
      : null,
    postStatusChip(m),
  ];
}

// -------------------------------------------------------------------- state

function params() { return new URLSearchParams(location.search); }

function go(next, replace = false) {
  const url = next.toString() ? `?${next}` : location.pathname;
  history[replace ? 'replaceState' : 'pushState']({}, '', url);
  // Rebuilding the view would otherwise drop focus to the top of the page.
  const key = document.activeElement?.dataset?.key;
  Promise.resolve(render()).then(() => {
    if (key) document.querySelector(`[data-key="${key}"]`)?.focus();
  });
}

function link(paramsObj, cls, ...kids) {
  const next = new URLSearchParams();
  for (const [k, v] of Object.entries(paramsObj)) if (v != null) next.set(k, v);
  return el('a', {
    class: cls,
    href: `?${next}`,
    onclick: e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      shown = 0;
      go(next);
    },
  }, ...kids);
}

// The corpus-wide search index, fetched once. Before this existed, search
// could only see members the visitor had already opened — so from a cold load
// it found nothing, which is not a search.
// Every build rewrites the per-member files and search.json, and they are
// served from an archive.org item behind a CDN. Fetched by bare name the
// browser kept being handed the previous build's copy — Grassley's first four
// letters had thumbnails in the file the item was serving and none in the file
// the page received, so the wall showed "preview coming soon" over pictures
// that existed. The stamp changes when the files do, which busts the cache on
// a rebuild and lets everything be cached hard in between.
const v = () => `?v=${INDEX.stamp || INDEX.built || ''}`;

async function loadSearch() {
  if (SEARCH) return SEARCH;
  if (!searchLoading) {
    searchLoading = fetch((INDEX.search_url || 'payload/search.json') + v())
      .then(r => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(d => { SEARCH = d; return d; })
      .catch(err => { SEARCH = { failed: String(err.message || err) }; return SEARCH; });
  }
  return searchLoading;
}

async function lettersOf(bioguide) {
  if (memberCache.has(bioguide)) return memberCache.get(bioguide);
  const response = await fetch(`${DATA_BASE}${bioguide}.json${v()}`);
  const rows = response.ok ? await response.json() : [];
  memberCache.set(bioguide, rows);
  return rows;
}

function tally(rows, field) {
  const counts = new Map();
  for (const row of rows) {
    const v = get(row, field);
    if (v) counts.set(v, (counts.get(v) || 0) + 1);
  }
  return [...counts.entries()].sort((a, b) => b[1] - a[1]);
}

function yearsOf(rows) {
  const counts = new Map();
  for (const row of rows) {
    const iso = get(row, 'date');
    if (!iso) continue;
    const y = Number(iso.slice(0, 4));
    counts.set(y, (counts.get(y) || 0) + 1);
  }
  return counts;
}

// ---------------------------------------------------------------- fragments

function sparkline(counts, from, to) {
  const span = to - from + 1;
  if (span <= 0 || !counts.size) return el('span');
  const max = Math.max(...counts.values());
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'spark');
  svg.setAttribute('viewBox', `0 0 ${span * 3} 22`);
  svg.setAttribute('preserveAspectRatio', 'none');
  svg.setAttribute('aria-hidden', 'true');
  for (const [year, n] of counts) {
    const h = Math.max(1.5, (n / max) * 22);
    const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    rect.setAttribute('x', (year - from) * 3);
    rect.setAttribute('y', 22 - h);
    rect.setAttribute('width', 2.2);
    rect.setAttribute('height', h);
    svg.append(rect);
  }
  return svg;
}


// The letter itself, shown as its first page. Measured on 50 at random, one
// request at a time: 65% of these PDFs do carry a text layer, which is the
// opposite of what an earlier 21-file sample claimed. The page is still the
// primary thing to show — it is the signed original — but "they are mostly
// scans" was not true and is not a reason for anything.
function topicTags(row) {
  const raw = get(row, 'topics');
  if (!raw) return null;
  // text_topics (#1521) is the subset of `topics` the letter's own full text
  // was matched against, as opposed to caucus/committee attribution, rule-based
  // tagging from the subject/recipient fields, hand review or recipient-implied
  // topics. Robin's label for that subset: "Mentioned in the letter".
  const fromText = new Set((get(row, 'text_topics') || '').split(',').filter(Boolean));
  return raw.split(',').filter(Boolean).map(t => {
    const mentioned = fromText.has(t);
    const a = link({ view: 'search', q: t }, mentioned ? 'topic topic-mentioned' : 'topic', t);
    if (mentioned) a.title = 'Mentioned in the letter';
    return a;
  });
}

// Notes joining this letter to another by hand (vocabulary/letter-related.csv):
// "Supports" on a supporting document, "Supporting document" on the letter it
// supports. Each names the other letter and opens its PDF.
const relatedNotes = row => (INDEX.related || {})[get(row, 'digest')] || [];

// The years to give as this Congress's own (#2047). INDEX.span runs from the
// oldest letter to the newest, and a letter written years earlier but posted
// during this Congress is kept here, so one 1986 letter made the 113th read
// "1986 to 2015". Count only years inside the Congress's own dates.
const congressYears = () => {
  const k = INDEX.congress || {};
  return k.start && k.end
    ? [+k.start.slice(0, 4), +k.end.slice(0, 4)] : INDEX.span || [];
};

function letterYears() {
  const [lo, hi] = congressYears();
  const years = Object.keys(INDEX.years || {}).map(Number)
    .filter(y => y >= lo && y <= hi).sort((a, b) => a - b);
  const first = years[0] ?? lo, last = years[years.length - 1] ?? hi;
  return first === last ? `${first}` : `${first} to ${last}`;
}

// A letter dated before the posting member held the address it was found at:
// another member's, or an older one, posted later (#239, #1284). It keeps its
// own date and is placed by the file's first capture.
const postedLater = row => (INDEX.posted_later || {})[get(row, 'digest')] || '';

// A signer's name if their page exists in this Congress's explorer, else
// their bioguide ID (#41): a cosigner who did not themselves serve this
// Congress, or whose own page has no letters, still gets named.
const signerName = id => byId.get(id)?.name || id;

// "Posted by" on a cosigned copy (this isn't this member's own letter), and
// "Also signed by" on the poster's own row when the signature names others
// (#41). Plain text, not links: a cosigner may have no page of their own in
// this Congress to link to.
function cosignNote(row) {
  const poster = get(row, 'poster');
  const signers = (get(row, 'signers') || '').split(',').filter(Boolean);
  if (poster) return `Posted by ${signerName(poster)}`;
  if (get(row, 'direction') === '' && signers.length)
    return `Also signed by ${signers.map(signerName).join(', ')}`;
  return null;
}

function relatedLine(row) {
  const notes = relatedNotes(row);
  const later = postedLater(row);
  const cosign = cosignNote(row);
  if (!notes.length && !later && !cosign) return null;
  return el('span', { class: 'related' },
    ...(cosign ? [cosign] : []),
    ...(later ? [`${cosign ? ' · ' : ''}Posted later: first captured on this site ${later}, after the letter's date`] : []),
    ...notes.flatMap(([label, title, url], i) => [
      (i || later || cosign) ? ' · ' : '', `${label}: `,
      el('a', { href: url, target: '_blank', rel: 'noopener' }, title),
    ]));
}

function shot(row) {
  const src = thumbUrl(row);
  const subject = get(row, 'subject');
  const recipient = get(row, 'recipient');
  const caption = subject || recipient || get(row, 'key').split('/').pop();
  return el('a', {
    class: 'shot',
    href: waybackUrl(row),
    target: '_blank',
    rel: 'noopener',
    title: get(row, 'key'),
  },
    el('span', { class: get(row, 'excerpt') ? 'frame text' : 'frame' },
      // A letter that is not a PDF has no picture: the card shows how it opens,
      // from the text read off the archived page (#1330).
      get(row, 'excerpt')
        ? el('span', { class: 'excerpt' },
          el('span', { class: 'kind' }, get(row, 'kind') === 'pdf' ? 'PDF, text read from it'
            : /\.docx?$/i.test(get(row, 'key')) ? 'Word document' : 'Archived web page'),
          get(row, 'excerpt'))
        :
      // Asked for whether or not it has been rendered yet, and replaced by the
      // placeholder if it is not there. The alternative was for the build to
      // record which pictures exist, which tied every member file to the
      // renderer's progress and meant re-uploading all 514 of them to the item
      // after every build — at the five files a minute the item accepts, a
      // loop that could not keep up with the renderer feeding it.
      //
      // Images are lazy, so a letter nobody scrolls to never asks, and the
      // misses shrink as coverage grows.
      src
        ? el('img', {
          src, loading: 'lazy', alt: '', width: 170, height: 220,
          onerror: event => event.target.replaceWith(
            el('span', { class: 'none' }, 'Preview coming soon')),
        })
        // Every letter here is a document now, so the old "Press release"
        // fallback labelled nothing that exists — the handful of non-pdf rows
        // are letters whose web server gave them the wrong content type.
        : el('span', { class: 'none' }, 'Preview coming soon')),
    el('span', { class: 'cap' }, caption),
    (() => { const t = topicTags(row); return t && t.length ? el('span', { class: 'topics' }, t) : null; })(),
    el('span', { class: 'when', title: dateSource(row) || null }, when(row),
      recipient && subject ? ` · ${recipient}` : ''),
  );
}

function wall(rows) {
  const limit = shown || WALL;
  const box = el('div', { class: 'wall' },
    // A card is itself a link, and a link cannot hold another, so a related
    // note sits just under its card rather than inside it.
    ...rows.slice(0, limit).map(row => {
      const note = relatedLine(row);
      return note ? el('div', { class: 'shotwrap' }, shot(row), note) : shot(row);
    }));
  const out = el('div', {}, box);
  if (rows.length > limit) {
    out.append(el('button', {
      class: 'more',
      onclick: () => { shown = limit + WALL; render(); },
    }, `Show more — ${num(rows.length - limit)} more letters`));
  }
  return out;
}

function table(rows, opts = {}) {
  const limit = shown || ROWS;
  const body = el('tbody');
  for (const row of rows.slice(0, limit)) {
    const member = opts.member || byId.get(opts.lookup?.(row));
    body.append(el('tr', {},
      el('td', { class: 'wh', title: dateSource(row) || null }, when(row)),
      opts.showMember
        ? el('td', { class: 'who' },
          member ? link({ member: member.id }, null, member.name) : '—')
        : null,
      el('td', { class: 'who' },
        get(row, 'recipient')
          ? link({ to: get(row, 'recipient') }, null, get(row, 'recipient'))
          : el('span', { class: 'faint' }, 'not named')),
      el('td', { class: 'sub2' },
        get(row, 'subject') || el('span', { class: 'faint' }, '—'),
        (() => { const t = topicTags(row); return t && t.length ? el('span', { class: 'topics' }, t) : null; })(),
        relatedLine(row)),
      el('td', {},
        el('a', {
          href: waybackUrl(row), target: '_blank', rel: 'noopener',
          class: 'small',
        }, get(row, 'kind') === 'pdf' ? 'PDF' : 'page')),
    ));
  }
  const out = el('div', {},
    el('table', { class: 'letters' },
      el('thead', {}, el('tr', {},
        el('th', {}, 'Date'),
        opts.showMember ? el('th', {}, 'Member') : null,
        el('th', {}, 'Sent to'),
        el('th', {}, 'Scope of letter'),
        el('th', {}, ''))),
      body));
  if (rows.length > limit) {
    out.append(el('button', {
      class: 'more',
      onclick: () => { shown = limit + ROWS; render(); },
    }, `Show more — ${num(rows.length - limit)} more letters`));
  }
  return out;
}

function rankList(entries, makeLink, limit = 14) {
  const max = entries.length ? entries[0][1] : 1;
  const list = el('ul', { class: 'rank' });
  for (const [name, n] of entries.slice(0, limit)) {
    list.append(el('li', {},
      el('span', { class: 'nm' }, makeLink(name)),
      el('span', { class: 'track' },
        el('i', { style: `width:${Math.max(4, (n / max) * 100)}%` })),
      el('span', { class: 'n tab' }, num(n)),
    ));
  }
  return list;
}

// -------------------------------------------------------------------- views

function viewMembers() {
  const p = params();
  const q = (p.get('q') || '').toLowerCase();
  const ch = p.get('chamber') || '';
  const party = p.get('party') || '';
  const sort = p.get('sort') || 'letters';

  let list = MEMBERS.filter(m => {
    if (q) {
      // The state CODE has to match exactly. As a substring, "ca" also finds
      // Cassidy and McCarthy — 108 members for a query meaning California's
      // 54. The state NAME matches loosely, which is what makes the written
      // abbreviations work without listing them: Calif, Tenn, Penn, Mass and
      // Wash are all prefixes of the state they stand for.
      const code = (m.state || '').toLowerCase();
      const hit = m.name.toLowerCase().includes(q)
        || code === q
        || stateName(m.state).toLowerCase().includes(q);
      if (!hit) return false;
    }
    if (ch && m.chamber !== ch) return false;
    if (party && !(m.party || '').startsWith(party)) return false;
    return true;
  });
  if (sort === 'name') list = [...list].sort((a, b) => a.last.localeCompare(b.last));
  else if (sort === 'state') list = [...list].sort((a, b) =>
    (a.state || '').localeCompare(b.state || '') || a.last.localeCompare(b.last));
  else list = [...list].sort((a, b) => b.letters - a.letters);

  const setParam = (key, value) => {
    const next = params();
    if (value) next.set(key, value); else next.delete(key);
    go(next, true);
  };

  const controls = el('div', { class: 'controls' },
    el('input', {
      type: 'search', value: p.get('q') || '',
      placeholder: 'Name or state — California, Calif, CA, or a member’s name',
      oninput: e => {
        const next = params();
        if (e.target.value) next.set('q', e.target.value); else next.delete('q');
        history.replaceState({}, '', `?${next}`);
        render();
        const box = $('.controls input[type=search]');
        if (box) { box.focus(); box.setSelectionRange(box.value.length, box.value.length); }
      },
    }),
    el('select', { 'aria-label': 'Chamber', 'data-key': 'chamber', onchange: e => setParam('chamber', e.target.value) },
      el('option', { value: '', selected: !ch }, 'Both chambers'),
      el('option', { value: 'sen', selected: ch === 'sen' }, 'Senate'),
      el('option', { value: 'rep', selected: ch === 'rep' }, 'House')),
    el('select', { 'aria-label': 'Party', 'data-key': 'party', onchange: e => setParam('party', e.target.value) },
      el('option', { value: '', selected: !party }, 'Any party'),
      el('option', { value: 'Democrat', selected: party === 'Democrat' }, 'Democrat'),
      el('option', { value: 'Republican', selected: party === 'Republican' }, 'Republican'),
      el('option', { value: 'Independent', selected: party === 'Independent' }, 'Independent')),
    el('select', { 'aria-label': 'Sort by', 'data-key': 'sort', onchange: e => setParam('sort', e.target.value) },
      el('option', { value: 'letters', selected: sort === 'letters' }, 'Most letters'),
      el('option', { value: 'name', selected: sort === 'name' }, 'By surname'),
      el('option', { value: 'state', selected: sort === 'state' }, 'By state')),
    el('span', { class: 'count tab', role: 'status' },
      `${num(list.length)} of ${num(MEMBERS.length)} members`),
  );

  // Say what the order means. The count is how many letters we ARCHIVED, not
  // how many a member wrote, and an unlabelled ranking reads as the latter.
  const none = MEMBERS.length - INDEX.members_with_letters;
  const orderNote = {
    letters: 'Ordered by how many letters have been archived.'
      + (none > 0 ? ` The ${num(none)} members with no letters found come last; `
        + 'each one’s page links to their website as archived during this Congress.' : ''),
    name: 'In alphabetical order by surname.',
    state: 'Grouped by state.',
  }[sort];

  const limit = shown || CARDS;
  const grid = el('div', { class: 'grid' });
  const [from, to] = INDEX.span || [2000, 2026];
  for (const m of list.slice(0, limit)) {
    grid.append(link({ member: m.id }, 'card',
      el('span', { class: 'top' },
        el('span', { class: 'nm' }, m.name),
        el('span', { class: 'ct tab' }, num(m.letters))),
      el('span', { class: 'meta' }, memberBadges(m),
        m.since
          ? el('span', { class: 'since', title: 'Dates of service' },
            service(m))
          : null),
      m.top.length
        ? el('span', { class: 'with' }, `wrote to ${m.top.slice(0, 2).join(', ')}`)
        : el('span', { class: 'with faint' }, m.letters
          ? 'no recipients named in filenames'
          : m.wayback && m.wayback.days
            ? `no letters found · site archived on ${num(m.wayback.days)} `
              + `${m.wayback.days === 1 ? 'day' : 'days'}`
            : 'no letters found'),
    ));
  }

  const out = el('div', {},
    el('h1', { class: 'hero' }, '119th Congress (2025-26)'),
    el('p', { class: 'dates' }, 'January 3, 2025 – January 3, 2027'),
    el('p', { class: 'sub' },
      el('b', {}, num(INDEX.letters)), ' letters published on ',
      el('b', {}, num(INDEX.members_with_letters)),
      ' members of Congress, archived from their own websites by the Wayback Machine, ',
      `${letterYears()}. `,
      'Select a Congressperson to see who they wrote to and about what.'),
    el('p', { class: 'note' },
      'This is what the Wayback Machine has archived — not every letter '
      + 'Congress has written.'),
    controls,
    orderNote ? el('p', { class: 'small muted', style: 'margin:-.6rem 0 1.2rem' },
      orderNote) : null,
    grid);

  if (list.length > limit) {
    out.append(el('button', {
      class: 'more',
      onclick: () => { shown = limit + CARDS; render(); },
    }, `Show more — ${num(list.length - limit)} more members`));
  }
  if (!list.length) out.append(el('div', { class: 'empty' }, 'No members match those filters.'));
  return out;
}

async function viewMember(id) {
  const m = byId.get(id);
  if (!m) return el('div', { class: 'empty' }, 'No such member.');
  // No member file is written for a member with no letters; don't ask for it.
  let all = (m.letters || m.received || m.posted || m.cosigned) ? await lettersOf(id) : [];
  // A &topic= param (from the Patterns/Topics by state page, #2271) narrows
  // this member's whole page to just the letters tagged with that one topic,
  // the same tag topicTags() reads and links from.
  const topicFilter = params().get('topic');
  if (topicFilter) {
    all = all.filter(r => (get(r, 'topics') || '').split(',').filter(Boolean).includes(topicFilter));
  }
  // A short caveat under the member's name (#13), from data/member-notes.csv
  // via build_congress.py's member_notes(): so far only Jesse Jackson Jr.,
  // whose two websites overlapped and one of which also carried campaign
  // material that is deliberately left out of this corpus.
  const noteBox = m.note ? el('p', { class: 'note' }, m.note) : null;
  const topicNotice = topicFilter
    ? el('p', { class: 'note' },
        `Showing only letters about ${topicFilter}. `,
        link({ member: id }, null, 'Clear filter'))
    : null;
  // Four lists (Robin, 17 November 2026, #175, #352; cosigned added #41):
  // letters this member's office wrote; letters written to them (posted on
  // their site, or found on another site and addressed to them, "As
  // recipient"); documents with no member at either end that the office
  // posted; and letters whose resolved signature block names this member,
  // posted by someone else ("cosigned").
  const dirOf = r => get(r, 'direction') || '';
  const groups = {
    written: all.filter(r => !dirOf(r)),
    received: all.filter(r => ['to', 'received'].includes(dirOf(r))),
    posted: all.filter(r => dirOf(r) === 'neither'),
    cosigned: all.filter(r => dirOf(r) === 'cosigned'),
  };
  const LABELS = {
    written: 'Letters written', received: 'Letters Posted on Website As Received',
    posted: 'Other documents posted', cosigned: 'Cosigned, posted by someone else',
  };
  const pdir = params().get('dir');
  const dir = groups[pdir]?.length ? pdir
    : ['written', 'received', 'posted', 'cosigned'].find(k => groups[k].length) || 'written';
  const rows = groups[dir];
  if (!all.length) {
    return el('div', {},
      link({ view: 'members' }, 'back', '← All members'),
      el('div', { class: 'panel' },
        el('div', { class: 'dhead' }, el('h2', {}, m.name),
          el('span', { class: 'meta' }, memberBadges(m))),
        wikidataLine(m),
        noteBox),
      el('div', { class: 'empty' },
        el('p', {}, topicFilter
          ? `No letters from ${m.name} about ${topicFilter} were found in this Congress. `
          : 'No letters were found on this member’s website from this Congress.'),
        topicFilter ? link({ member: id }, null, 'Clear filter') : archivedSite(m)));
  }

  const p = params();
  const asList = p.get('as') === 'list';
  const recipients = tally(groups.written, 'recipient');
  const counts = yearsOf(groups.written);
  const years = [...counts.keys()].sort();
  const dated = rows.filter(r => ['day', 'letterhead', 'month']
    .includes(get(r, 'precision'))).length;

  const switchTo = next => {
    const q = params();
    if (next === 'list') q.set('as', 'list'); else q.delete('as');
    shown = 0;
    go(q);
  };

  return el('div', {},
    link({ view: 'members' }, 'back', '← All members'),
    el('div', { class: 'panel' },
      el('div', { class: 'dhead' },
        el('h2', {}, m.name),
        el('span', { class: 'meta' }, memberBadges(m)),
        el('a', {
          href: siteHref(m), target: '_blank', rel: 'noopener',
          class: 'small', style: 'margin-left:auto',
          title: m.wayback && m.wayback.last
            ? 'The website as the Wayback Machine archived it during this Congress' : null,
        }, siteName(m))),
      wikidataLine(m),
      noteBox,
      topicNotice,
      el('div', { class: 'stats' },
        el('div', {},
          el('span', { class: 'v tab' }, num(groups.written.length)),
          el('span', { class: 'k' },
            years.length
              ? (years[0] === years[years.length - 1]
                ? `Letters written, ${years[0]}`
                : `Letters written, ${years[0]}–${years[years.length - 1]}`)
              : 'Letters written')),
        groups.received.length
          ? el('div', {}, el('span', { class: 'v tab' }, num(groups.received.length)),
            el('span', { class: 'k' }, 'Letters Posted on Website As Received'))
          : null,
        m.since
          ? el('div', {},
            el('span', { class: 'v tab' }, service(m)),
            el('span', { class: 'k' }, 'Dates of service'))
          : null,
        el('div', {}, el('span', { class: 'v tab' }, num(recipients.length)),
          el('span', { class: 'k' }, 'Recipients')),
      )),
    el('div', { class: 'cols' },
      el('div', {},
        (groups.received.length || groups.posted.length || groups.cosigned.length)
          ? el('div', { class: 'toggle dirs', role: 'group', 'aria-label': 'Which letters' },
            ...['written', 'received', 'posted', 'cosigned'].filter(k => groups[k].length).map(k =>
              el('button', {
                'aria-pressed': String(k === dir),
                onclick: () => { const q = params(); if (k === 'written') q.delete('dir'); else q.set('dir', k); shown = 0; go(q); },
              }, `${LABELS[k]} (${num(groups[k].length)})`)))
          : null,
        el('div', { class: 'controls' },
          el('div', { class: 'toggle' },
            el('button', {
              'aria-pressed': String(!asList),
              onclick: () => switchTo('wall'),
            }, 'The letters'),
            el('button', {
              'aria-pressed': String(asList),
              onclick: () => switchTo('list'),
            }, 'As a list')),
          el('span', { class: 'count tab' },
            `${num(dated)} of ${num(rows.length)} have an exact date`)),
        el('p', { class: 'note' },
          dir === 'received'
            ? `Letters written to ${m.name}: those posted on ${siteName(m)}, and those `
              + 'addressed to them that other members posted ("As recipient").'
            : dir === 'cosigned'
            ? `Letters another member's office posted whose signature block names ${m.name} `
              + 'as a signer too (resolved by surname and checked against the dates they served).'
            : 'These are the letters the Wayback Machine has archived from '
              + `${siteName(m)} — not necessarily everything this office published.`),
        // A received or cosigned copy may have been posted by another member,
        // whom the row does not name as "member"; the list leaves its member
        // column empty rather than naming this one (relatedLine says who did).
        asList ? table(rows, { member: ['received', 'cosigned'].includes(dir) ? null : m }) : wall(rows)),
      el('div', {},
        el('div', { class: 'panel' },
          el('h3', {}, 'Who they wrote to'),
          recipients.length
            ? rankList(recipients, name => link({ to: name }, null, name))
            : el('p', { class: 'faint small' },
              'This office doesn’t name recipients in its file names, so we '
              + 'can’t tell who these went to.')),
        years.length > 1
          ? el('div', { class: 'panel' },
            el('h3', {}, 'By year'),
            rankList([...counts.entries()].sort((a, b) => b[0] - a[0]),
              y => link({ year: y }, null, String(y)), 12))
          : null,
        // Committees/caucuses this member wrote letters as (#2324), from
        // build_site.py's own committees.py/caucuses.py label match -- not a
        // membership roster, just which of their own letters carry one of
        // those names as a topic. Each links through the same ?topic= filter
        // the Patterns/Topics-by-state cross-links use (#2271).
        (m.committees || []).length
          ? el('div', { class: 'panel' },
            el('h3', {}, 'Caucuses & committees'),
            rankList(m.committees, name => link({ member: m.id, topic: name }, null, name)))
          : null)),
  );
}

function viewRecipients() {
  const p = params();
  const q = (p.get('q') || '').toLowerCase();
  const all = INDEX.recipients || [];
  // Filtering only the 200 carried in index.json meant the box answered "no
  // matches" for 3,970 recipients that exist. If the search index is already
  // in memory it knows them all; if it is not, this kicks off the fetch and
  // re-renders, so the first search of a rare name fills in a moment later.
  let pool = all;
  if (q && SEARCH && !SEARCH.failed && Array.isArray(SEARCH.recipients)) {
    const tally = new Map();
    for (const row of SEARCH.rows) {
      if (row[1] < 0) continue;
      const name = SEARCH.recipients[row[1]];
      if (!name.toLowerCase().includes(q)) continue;
      tally.set(name, (tally.get(name) || 0) + 1);
    }
    if (tally.size) pool = [...tally.entries()].sort((a, b) => b[1] - a[1]);
  } else if (q && !SEARCH) {
    loadSearch().then(() => render());
  }
  const list = q ? pool.filter(([name]) => name.toLowerCase().includes(q)) : all;
  const limit = shown || CARDS;
  const max = all.length ? all[0][1] : 1;

  const grid = el('div', { class: 'grid' });
  for (const [name, n] of list.slice(0, limit)) {
    grid.append(link({ to: name }, 'card',
      el('span', { class: 'top' },
        el('span', { class: 'nm' }, name),
        el('span', { class: 'ct tab' }, num(n))),
      el('span', { class: 'track', style: 'width:100%;height:.55rem;background:var(--tint);border-radius:3px;overflow:hidden' },
        el('i', {
          style: `display:block;height:100%;width:${Math.max(3, (n / max) * 100)}%;`
            + 'background:var(--active);opacity:.5',
        })),
    ));
  }

  const out = el('div', {},
    el('h1', { class: 'hero' }, 'Who gets these letters'),
    el('p', { class: 'sub' },
      el('b', {}, num(INDEX.recipients_total || all.length)),
      // Robin's wording, #1914.
      ' agencies, officials and companies have been written to by this Congress ',
      'and have been archived in the Wayback Machine. ',
      INDEX.recipients_total && INDEX.recipients_total > all.length
        ? `Below are the ${num(all.length)} most written-to recipients. ` : '',
      'We group an agency with the people who ran it, so letters to the EPA and ',
      'letters to its administrator show up together.'),
    el('div', { class: 'controls' },
      el('input', {
        type: 'search', value: p.get('q') || '', placeholder: 'Filter recipients',
        oninput: e => {
          const next = params();
          if (e.target.value) next.set('q', e.target.value); else next.delete('q');
          history.replaceState({}, '', `?${next}`);
          render();
          const box = $('.controls input[type=search]');
          if (box) { box.focus(); box.setSelectionRange(box.value.length, box.value.length); }
        },
      }),
      el('span', { class: 'count tab', role: 'status' }, `showing ${num(list.length)}`)),
    grid);
  if (list.length > limit) {
    out.append(el('button', {
      class: 'more', onclick: () => { shown = limit + CARDS; render(); },
    }, `Show more — ${num(list.length - limit)} more`));
  }
  return out;
}

async function viewRecipient(name) {
  // WHICH MEMBERS WROTE TO THIS RECIPIENT — asked of the search index, not
  // guessed from the member cards.
  //
  // This used to keep only members with this recipient in their top three:
  //
  //     MEMBERS.filter(m => m.top.includes(name))
  //
  // which is right for the handful of correspondents everyone writes to and
  // wrong for everyone else. 107 of the 200 recipients on the recipients page
  // had no member with them in a top three at all, so the page announced
  // "37 letters in total" and then listed none of them. Amazon, Google, the
  // Army, the Federal Election Commission, the Office of the Inspector
  // General — over half the page led somewhere empty.
  //
  // search.json already carries a recipient for every letter, so it can
  // answer the question exactly. It is one fetch, cached after the first.
  const search = await loadSearch();
  let counts = new Map();          // bioguide -> letters to this recipient
  if (search && !search.failed && Array.isArray(search.recipients)) {
    const slot = search.recipients.indexOf(name);
    if (slot >= 0) {
      for (const row of search.rows) {
        if (row[1] !== slot) continue;
        const id = search.members[row[0]];
        counts.set(id, (counts.get(id) || 0) + 1);
      }
    }
  }

  // The totals index holds only the 200 commonest recipients, so for anything
  // rarer it reports nothing. The search index knows them all.
  const fromIndex = (INDEX.recipients || []).find(([n]) => n === name)?.[1] ?? 0;
  const fromSearch = [...counts.values()].reduce((sum, n) => sum + n, 0);
  const indexCount = fromIndex || fromSearch;

  // Busiest first, and bounded: "The President" is 289 members, and a page
  // that fetches 289 files before it draws anything is its own kind of broken.
  const RECIPIENT_MEMBERS = 40;
  let ids = [...counts.entries()].sort((a, b) => b[1] - a[1]).map(([id]) => id);
  const withheld = Math.max(0, ids.length - RECIPIENT_MEMBERS);
  ids = ids.slice(0, RECIPIENT_MEMBERS);

  // If search could not be loaded at all, fall back to the old behaviour
  // rather than showing nothing.
  const candidates = ids.length
    ? ids.map(id => byId.get(id)).filter(Boolean)
    : MEMBERS.filter(m => m.top.includes(name));

  const loaded = await Promise.all(candidates.map(async m =>
    [m, (await lettersOf(m.id)).filter(r => !['received', 'cosigned'].includes(get(r, 'direction') || '') && get(r, 'recipient') === name)]));
  const pairs = loaded.filter(([, rows]) => rows.length)
    .sort((a, b) => b[1].length - a[1].length);
  const total = pairs.reduce((sum, [, rows]) => sum + rows.length, 0);

  return el('div', {},
    link({ view: 'recipients' }, 'back', '← All recipients'),
    el('div', { class: 'panel' },
      el('div', { class: 'dhead' }, el('h2', {}, name)),
      el('div', { class: 'stats' },
        el('div', {}, el('span', { class: 'v tab' }, num(indexCount)),
          el('span', { class: 'k' }, 'Letters in total')),
        el('div', {}, el('span', { class: 'v tab' }, num(pairs.length)),
          el('span', { class: 'k' }, 'Members shown')),
      )),
    withheld
      ? el('p', { class: 'note' },
        `${num(withheld)} more members also wrote to ${name}. The busiest `
        + `${RECIPIENT_MEMBERS} are shown here; the rest are on their own pages.`)
      : null,
    pairs.length
      ? el('div', {}, ...pairs.map(([m, rows]) =>
        el('div', { class: 'panel' },
          el('h3', {}, link({ member: m.id }, null, m.name), ` · ${num(rows.length)}`),
          el('div', { class: 'wall' }, ...rows.slice(0, 12).map(shot)))))
      : el('div', { class: 'empty' },
        total === 0 && indexCount > 0
          ? 'Could not load the letters for this recipient — try reloading.'
          : 'No letters loaded for this recipient.'));
}

function viewTimeline() {
  const years = INDEX.years || {};
  const entries = Object.entries(years).map(([y, n]) => [Number(y), n])
    .sort((a, b) => a[0] - b[0]);
  if (!entries.length) return el('div', { class: 'empty' }, 'No dated letters.');
  // Draw this Congress's own years (#2152). Older letters posted later are kept
  // here too, and eight of them stretched the 113th's chart back to 1986. They
  // are listed under the chart instead, so they can still be opened.
  const [lo, hi] = congressYears();
  const own = entries.filter(([y]) => y >= lo && y <= hi);
  const drawn = own.length ? own : entries;
  const others = entries.filter(e => !drawn.includes(e));
  const from = drawn[0][0], to = drawn[drawn.length - 1][0];
  const max = Math.max(...drawn.map(e => e[1]));
  const count = to - from + 1, step = Math.ceil(count / 8);

  const bars = el('div', { class: 'bars' });
  for (let y = from; y <= to; y++) {
    const n = years[String(y)] || 0;
    bars.append(el('button', {
      style: `height:${n ? Math.max(2, (n / max) * 100) : 0}%`,
      title: `${y}: ${num(n)} letters`,
      'aria-label': `${y}, ${n} letters`,
      onclick: () => { const q = params(); q.set('year', y); q.delete('view'); shown = 0; go(q); },
    }));
  }

  const fromLetter = (INDEX.precisions || {}).letterhead || 0;
  const fromName = ((INDEX.precisions || {}).day || 0) + ((INDEX.precisions || {}).month || 0)
    + ((INDEX.precisions || {}).year || 0);
  const fromPdf = (INDEX.precisions || {}).scanned || 0;
  const guessed = (INDEX.precisions || {})['captured-by'] || 0;

  return el('div', {},
    el('h1', { class: 'hero' }, 'Letters over time'),
    el('p', { class: 'sub' },
      'Click any year to read what was sent that year. ',
      el('span', { class: 'muted' },
        'Keep in mind this chart shows when letters were '),
      el('span', { class: 'muted' }, el('em', {}, 'archived')),
      el('span', { class: 'muted' },
        ', not everything Congress sent.')),
    el('div', { class: 'panel' }, bars,
      el('div', { class: 'axis' },
        // Each label sits under the middle of its own bar.
        ...Array.from({ length: Math.ceil(count / step) }, (_, i) => el('span', {
          style: `position:absolute;left:${((i * step + 0.5) / count) * 100}%;`
            + 'transform:translateX(-50%)',
        }, from + i * step))),
      others.length
        ? el('p', { class: 'small' },
          'Letters from other years, found on websites during this Congress: ',
          ...others.flatMap(([y, n], i) => [i ? ', ' : '',
            link({ year: y }, null, `${y} (${num(n)} ${n === 1 ? 'letter' : 'letters'})`)]),
          '.')
        : null),
    el('div', { class: 'panel' },
      el('h3', {}, 'How we know when a letter was sent'),
      el('p', { class: 'small' },
        'In this order, and the site always tells you which one it used '
        + '(hover a date to see which).'),
      el('ul', { class: 'rank' },
        el('li', {}, el('span', { class: 'nm' },
          el('b', {}, 'The letter states its own date. '),
          'Read from its text — a letterhead or dateline. Exact.'),
          el('span', { class: 'n tab' }, num(fromLetter))),
        el('li', {}, el('span', { class: 'nm' },
          el('b', {}, 'The date is in the file name. '),
          'Used when the letter itself does not say. Exact.'),
          el('span', { class: 'n tab' }, num(fromName))),
        fromPdf
          ? el('li', {}, el('span', { class: 'nm' },
            el('b', {}, 'The PDF records when it was made. '),
            'Usually the day the letter was scanned and posted — close, but it '
            + 'can run a little late.'),
            el('span', { class: 'n tab' }, num(fromPdf)))
          : null,
        el('li', {}, el('span', { class: 'nm' },
          el('b', {}, 'None of those. '),
          'We show when the Wayback Machine first saw the file, written as '
          + '“by March 2016”. The letter existed by then, and may be older.'),
          el('span', { class: 'n tab' }, num(guessed))))));
}

async function viewYear(yearText) {
  const year = Number(yearText);

  // Same shape as viewRecipient: ask the search index which members actually
  // wrote that year rather than loading everyone whose service span covers it.
  // The span filter was not WRONG, it was indiscriminate — 416 member files
  // fetched to draw the 2024 page, 316 for 2020. The index knows who, so only
  // the busiest are fetched and the page draws without pulling 12 MB first.
  //
  // search.json omits the few hundred letters that have neither a subject nor
  // a recipient, which is fine here: it is choosing WHICH members to load, and
  // every letter of a loaded member is still counted from the member's own file.
  const search = await loadSearch();
  let counts = new Map();
  if (search && !search.failed && Array.isArray(search.rows)) {
    for (const row of search.rows) {
      if (row[2] !== year) continue;
      counts.set(row[0], (counts.get(row[0]) || 0) + 1);
    }
  }
  const YEAR_MEMBERS = 40;
  let ids = [...counts.entries()].sort((a, b) => b[1] - a[1]).map(([i]) => i);
  const withheld = Math.max(0, ids.length - YEAR_MEMBERS);
  ids = ids.slice(0, YEAR_MEMBERS).map(i => search.members[i]);

  const candidates = ids.length
    ? ids.map(id => byId.get(id)).filter(Boolean)
    : MEMBERS.filter(m => m.span && m.span[0] <= year && year <= m.span[1]);

  const loaded = await Promise.all(candidates.map(async m =>
    [m, (await lettersOf(m.id)).filter(r => !['received', 'cosigned'].includes(get(r, 'direction') || '') &&
      (get(r, 'date') || '').startsWith(String(year)))]));
  const pairs = loaded.filter(([, rows]) => rows.length)
    .sort((a, b) => b[1].length - a[1].length);
  const rows = pairs.flatMap(([, r]) => r);
  const total = (INDEX.years || {})[String(year)] || 0;

  return el('div', {},
    link({ view: 'timeline' }, 'back', '← Timeline'),
    el('div', { class: 'panel' },
      el('div', { class: 'dhead' }, el('h2', {}, year)),
      el('div', { class: 'stats' },
        el('div', {}, el('span', { class: 'v tab' }, num(total)),
          el('span', { class: 'k' }, 'Letters')),
        el('div', {}, el('span', { class: 'v tab' }, num(pairs.length)),
          el('span', { class: 'k' }, 'Members')),
      )),
    withheld
      ? el('p', { class: 'note' },
        `${num(withheld)} more members also wrote in ${year}. The busiest `
        + `${YEAR_MEMBERS} are shown here; the rest are on their own pages.`)
      : null,
    el('div', { class: 'cols' },
      el('div', { class: 'panel' }, wall(rows)),
      el('div', { class: 'panel' },
        el('h3', {}, 'Wrote the most that year'),
        rankList(pairs.map(([m, r]) => [m.id, r.length]),
          id => link({ member: id }, null, byId.get(id)?.name || '—'), 14))));
}

// Full-text search, from the Pagefind index build/build_search.py writes into
// this explorer's pagefind/ folder. Loaded only when someone searches, and
// only once. An explorer built without the index (the template's own preview)
// says so instead.
let pagefindLoad = null;
const pagefind = () => (pagefindLoad ??= import('./pagefind/pagefind.js').catch(() => null));

// Pagefind escapes the letter's text and wraps matches in <mark>. Built as
// nodes, not inserted as markup: the excerpt is split on its <mark> tags and
// each piece decoded as text, so nothing in a letter can become markup.
const decodeEntities = t => t.replace(/&(lt|gt|quot|#39|#x27|amp);/g,
  m => ({ '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&#x27;': "'", '&amp;': '&' })[m]);
function excerptNodes(html) {
  const out = [];
  let marked = false;
  for (const piece of String(html || '').split(/(<mark>|<\/mark>)/)) {
    if (piece === '<mark>') { marked = true; continue; }
    if (piece === '</mark>') { marked = false; continue; }
    if (!piece) continue;
    const text = decodeEntities(piece);
    out.push(marked ? el('mark', {}, text) : text);
  }
  return out;
}

function fullTextResult(d) {
  const m = d.meta || {};
  const ids = (m.member_ids || '').split(';').filter(Boolean);
  const names = (m.members || '').split('; ');
  const who = ids.map((id, i) => link({ member: id }, null, names[i] || id));
  const row = [];                       // when() reads a letter row by column
  row[F.date] = m.date; row[F.precision] = m.precision;
  const date = m.date ? when(row, true) : '';
  return el('li', { class: 'fulltext' },
    el('a', { href: d.url, target: '_blank', rel: 'noopener', class: 'ft-title' }, m.title || 'Letter'),
    el('span', { class: 'ft-meta' },
      ...who.flatMap((a, i) => (i ? [', ', a] : [a])),
      m.recipient ? ` to ${m.recipient}` : '',
      date ? ` · ${date}` : '',
      m.source === 'ocr'
        ? el('span', { class: 'chip', title: 'Read by OCR from a scanned page; the excerpt may contain misreadings' }, 'OCR')
        : null),
    el('p', { class: 'ft-excerpt' }, ...excerptNodes(d.excerpt)));
}

function fullTextPanel(query) {
  const status = el('p', { class: 'small muted', role: 'status' }, 'Searching the text of the letters…');
  const list = el('ol', { class: 'fulltext-list' });
  const panel = el('div', { class: 'panel' },
    el('h2', { class: 'panel-h' }, 'In the letters’ own words'), status, list);
  (async () => {
    const pf = await pagefind();
    if (!pf) { status.textContent = 'Full-text search is not available for this explorer.'; return; }
    const res = await pf.search(query);
    const total = res.results.length;
    status.textContent = total
      ? `${num(total)} letters contain “${query}”.`
      : `No letter’s text contains “${query}”.`;
    let next = 0;
    const more = el('button', { class: 'more', type: 'button' });
    const page = async () => {
      const batch = await Promise.all(res.results.slice(next, next + 20).map(r => r.data()));
      next += batch.length;
      list.append(...batch.map(fullTextResult));
      if (next < total) { more.textContent = `Show more — ${num(total - next)} more`; if (!more.isConnected) panel.append(more); }
      else more.remove();
    };
    more.addEventListener('click', page);
    if (total) await page();
  })().catch(() => { status.textContent = 'Full-text search is unavailable right now.'; });
  return panel;
}

// ------------------------------------------------ vocabulary suggestions
//
// search.json carries the vocabulary as [tag, name, forms, broader] (#1449):
// the tags letters are filed under, the other words that mean each one, and
// the tag it sits under. Two uses here, both only ever offering something the
// index has letters for:
//
//   Filed under — a search for a word the vocabulary knows ("coronavirus",
//     "Environmental Protection Agency") names the tag it belongs to, so the
//     letters tagged with it but not using that word can be reached. Broader
//     and narrower tags are offered beside it.
//   Did you mean — a search that finds little is checked, as a phrase and
//     word by word, against the vocabulary, member and recipient names and the
//     words in letter descriptions, for something one or two keystrokes away.

const fold = s => (s || '').toLowerCase().normalize('NFKD')
  .replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

// Dotted initials count as one word, so "A.I." and "U.S." fold to the same
// word as "AI" and "US" (#1461): a single letter and a period, immediately
// followed by another letter, loses its period before the usual fold().
const foldInitials = s => (s || '').replace(/\b([A-Za-z])\.(?=[A-Za-z])/g, '$1');
const words = s => fold(foldInitials(s)).split(' ').filter(Boolean);

// A name or a piece of text matches a search term only as a whole word or
// phrase ("ai" is not inside Daines, Kaine or McCain, any more than "Robin"
// is named "Bin"; "bernie sanders" still matches the whole name), unless the
// term ends in "*", which asks for a word that starts with it instead
// ("clai*" finds Claire). #1461.
function wordMatch(text, rawNeedle) {
  const s = (rawNeedle || '').trim();
  if (!s) return false;
  const prefix = s.endsWith('*');
  const core = fold(foldInitials(prefix ? s.slice(0, -1) : s));
  if (!core) return false;
  const hay = words(text).join(' ');
  const esc = core.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const re = prefix ? new RegExp(`(^| )${esc}`) : new RegExp(`(^| )${esc}( |$)`);
  return re.test(hay);
}

// A topic matches a search only as a whole word or phrase, like everything
// else (#1461): "ai" is not Air Force, Foreign aid or Aviation. One allowance:
// a plain plural is the same word, as topics.py's tagging already treats it,
// so "vaccine" finds Vaccines and "tariffs" finds Tariff. A trailing "*" still
// asks for a prefix.
function topicMatch(name, rawNeedle) {
  const s = (rawNeedle || '').trim();
  if (wordMatch(name, s)) return true;
  if (s.endsWith('*')) return false;
  const core = fold(foldInitials(s));
  if (core.length < 3) return false;
  const forms = core.endsWith('es') ? [core.slice(0, -2), core.slice(0, -1)]
    : core.endsWith('s') ? [core.slice(0, -1)] : [`${core}s`, `${core}es`];
  return forms.some(f => wordMatch(name, f));
}

// Optimal string alignment distance, giving up once it passes `max`.
function editDistance(a, b, max) {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let prev2 = null, prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    let best = i;
    for (let j = 1; j <= b.length; j++) {
      let d = Math.min(prev[j] + 1, cur[j - 1] + 1,
        prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (prev2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
        d = Math.min(d, prev2[j - 2] + 1);
      }
      cur.push(d);
      if (d < best) best = d;
    }
    if (best > max) return max + 1;
    prev2 = prev; prev = cur;
  }
  return prev[b.length];
}

// How far off a word may be and still be a typo of it: none below five
// letters, where one keystroke is usually a different word (ice, ira, va);
// two from seven, which is what "fentynal" and "tarrifs" need.
const slack = n => (n < 5 ? 0 : n < 7 ? 1 : 2);

// The same test viewSearch applies, so a suggestion's count is what clicking
// it will show.
function rowMatches(data, row, needle) {
  const recipient = row[1] >= 0 ? data.recipients[row[1]] : '';
  return row[4].toLowerCase().includes(needle)
    || recipient.toLowerCase().includes(needle)
    || (row[6] || '').toLowerCase().includes(needle);
}
function countMatches(data, needle) {
  let n = 0;
  for (const row of data.rows) if (rowMatches(data, row, needle)) n++;
  return n;
}

// Members by name, or by another name the vocabulary has for them.
function membersNamed(data, rawNeedle) {
  const aka = (data && data.aka) || {};
  return MEMBERS.filter(m => wordMatch(m.name, rawNeedle)
    || (aka[m.id] || []).some(a => wordMatch(a, rawNeedle)));
}

let VOCAB = null;   // built from SEARCH once, on the first search that needs it
function vocabOf(data) {
  if (VOCAB && VOCAB.data === data) return VOCAB;
  const entries = (data.vocab || []).map(([tag, name, forms, broader]) =>
    ({ tag, name, forms: forms || [], broader, narrower: [], count: 0 }));
  const byTag = new Map(entries.map(e => [e.tag, e]));
  for (const row of data.rows) {
    for (const t of (row[6] || '').split(',')) {
      const e = t && byTag.get(t);
      if (e) e.count++;
    }
  }
  for (const e of entries) {
    const up = e.broader && byTag.get(e.broader);
    if (up) up.narrower.push(e);
  }
  // Exact lookups. A tag outranks another tag's form: "Defense" is a topic
  // and also one of the Department of Defense's names.
  const exact = new Map();
  for (const e of entries) {
    for (const f of [e.name, ...e.forms]) {
      const k = fold(f);
      if (k.length >= 3 && !exact.has(k)) exact.set(k, e);
    }
  }
  for (const e of entries) exact.set(fold(e.tag), e);

  // Phrases a whole query might be a typo of, with how many letters each finds.
  const phrases = new Map();
  const addPhrase = (text, n) => {
    const k = fold(text);
    if (k.length < 5 || !n) return;
    const was = phrases.get(k);
    if (!was || was.n < n) phrases.set(k, { text, n });
  };
  for (const e of entries) {
    addPhrase(e.tag, e.count);
    if (e.name) addPhrase(e.name, e.count);
    for (const f of e.forms) addPhrase(f, e.count);
  }
  for (const m of MEMBERS) {
    addPhrase(m.name, m.letters || 1);
    for (const a of (data.aka || {})[m.id] || []) addPhrase(a, m.letters || 1);
  }
  const recipientCounts = new Map();
  for (const row of data.rows) {
    if (row[1] >= 0) recipientCounts.set(row[1], (recipientCounts.get(row[1]) || 0) + 1);
  }
  for (const [i, n] of recipientCounts) addPhrase(data.recipients[i], n);

  // Single words, for a query that is right but for one misspelled word.
  const words = new Map();
  const addWords = text => {
    for (const w of fold(text).split(' ')) {
      if (w.length >= 3) words.set(w, (words.get(w) || 0) + 1);
    }
  };
  for (const row of data.rows) { addWords(row[4]); addWords(row[6]); }
  for (const name of data.recipients) addWords(name);
  for (const m of MEMBERS) {
    addWords(m.name);
    ((data.aka || {})[m.id] || []).forEach(addWords);
  }
  for (const e of entries) { addWords(e.name); e.forms.forEach(addWords); }

  VOCAB = { data, entries, byTag, exact, phrases, words };
  return VOCAB;
}

// The tag a query names, if it names one exactly.
function filedUnder(data, query) {
  const v = vocabOf(data);
  const e = v.exact.get(fold(query));
  return e && e.count ? e : null;
}

// The likeliest thing the visitor meant, or null. Only offered when it would
// find letters, and never the query itself.
function didYouMean(data, query) {
  const v = vocabOf(data);
  const q = fold(query);
  if (!q) return null;

  // Not a typo but the start of one: "immigra" is not misspelled, it is
  // unfinished. Offer up to two whole words it is the prefix of, the most
  // common first ("immigration" or "immigrants"), never the query itself,
  // which wordMatch() already ruled out as a whole word. Tried before any
  // edit-distance guess, since a real prefix is a surer signal than a typo
  // that happens to be a few edits away (#1461).
  if (q.length >= 4) {
    const picks = [...v.words].filter(([w]) => w.length > q.length && w.startsWith(q))
      .sort((a, b) => b[1] - a[1]).slice(0, 2).map(([w]) => w);
    if (picks.length) {
      const n = picks.reduce((s, t) => s + (countMatches(data, t) || membersNamed(data, t).length), 0);
      if (n) return { texts: picks, n, what: 'letter' };
    }
  }

  // The whole query against whole names and terms.
  let best = null;
  const max = slack(q.length);
  if (max) {
    for (const [k, p] of v.phrases) {
      if (k === q) return null;   // it is already a name the index knows
      const d = editDistance(q, k, max);
      if (d <= max && (!best || d < best.d || (d === best.d && p.n > best.n))) {
        best = { d, text: p.text, n: p.n };
      }
    }
  }
  if (best) {
    const n = countMatches(data, best.text.toLowerCase());
    if (n) return { texts: [best.text], n, what: 'letter' };
    const m = membersNamed(data, best.text.toLowerCase()).length;
    if (m) return { texts: [best.text], n: m, what: 'member' };
  }

  // Word by word: mend each word the index has never seen.
  const fixed = q.split(' ').map(w => {
    if (v.words.has(w) || slack(w.length) === 0) return w;
    let pick = null;
    for (const [cand, n] of v.words) {
      const d = editDistance(w, cand, slack(w.length));
      if (d <= slack(w.length) && (!pick || d < pick.d || (d === pick.d && n > pick.n))) {
        pick = { d, cand, n };
      }
    }
    return pick ? pick.cand : w;
  }).join(' ');
  if (fixed !== q) {
    const n = countMatches(data, fixed);
    if (n) return { texts: [fixed], n, what: 'letter' };
    const m = membersNamed(data, fixed).length;
    if (m) return { texts: [fixed], n: m, what: 'member' };
  }

  return null;
}

function vocabPanel(data, query, explained) {
  const e = filedUnder(data, query);
  if (!e) return null;
  const tagLink = (t, n) => el('span', {},
    link({ view: 'search', q: t.tag }, null, t.tag),
    el('span', { class: 'faint' }, ` (${num(n ?? t.count)})`));
  const sameAsTag = fold(query) === fold(e.tag);
  const up = e.broader ? vocabOf(data).byTag.get(e.broader) : null;
  const down = e.narrower.filter(t => t.count).sort((a, b) => b.count - a.count);
  if (sameAsTag && !up && !down.length && (explained || !e.name)) return null;
  return el('div', { class: 'note' },
    sameAsTag
      ? (explained ? null : el('p', {}, el('b', {}, e.tag), e.name ? `: ${e.name}.` : ': a topic in the vocabulary.'))
      : el('p', {}, `Letters about “${query}” are filed under `,
        el('b', {}, link({ view: 'search', q: e.tag }, null, e.tag)),
        e.name && fold(e.name) !== fold(query) ? ` (${e.name})` : '',
        ': ', el('b', {}, num(e.count)), e.count === 1 ? ' letter.' : ' letters.'),
    up && up.count
      ? el('p', { class: 'small' }, 'Broader: ', tagLink(up)) : null,
    down.length
      ? el('p', { class: 'small' }, 'Narrower: ',
        ...down.slice(0, 12).flatMap((t, i) => [i ? ' · ' : '', tagLink(t)]))
      : null);
}

// ------------------------------------------------------------- acronyms
//
// A search for "ice" or "ai" matches every description with those letters in
// it: justice, service, said, Maine. search.json says what such a search
// might stand for (#1448), and the letters that use it in that sense are put
// first: rank 0 tagged with it, rank 1 using it as a word or spelled out,
// rank 2 the letters merely containing the string.

let ACRO_MEMO = null;
function acronymOf(data, query) {
  if (ACRO_MEMO && ACRO_MEMO.data === data && ACRO_MEMO.query === query) return ACRO_MEMO.value;
  const value = acronymLookup(data, query);
  ACRO_MEMO = { data, query, value };
  return value;
}

function acronymLookup(data, query) {
  const q = (query || '').trim();
  if (!data || !data.acronyms || !/^[A-Za-z&]{2,8}$/.test(q)) return null;
  const meanings = data.acronyms[q.toUpperCase()];
  if (!meanings || !meanings.length) return null;
  const word = new RegExp(`(^|[^a-z0-9])${q.toLowerCase().replace('&', '\\&')}($|[^a-z0-9])`);
  const list = meanings.map(([meaning, tag, forms]) => ({ meaning, tag, forms, n: 0 }));
  const rank = (subject, recipient, topics) => {
    const tags = topics ? topics.split(',') : [];
    if (list.some(m => m.tag && tags.includes(m.tag))) return 0;
    const text = `${subject} ${recipient}`.toLowerCase();
    if (word.test(text) || list.some(m => m.forms.some(f => text.includes(f)))) return 1;
    return 2;
  };
  // Which meaning the letters lean to, for the order they are named in.
  for (const row of data.rows) {
    const recipient = row[1] >= 0 ? data.recipients[row[1]] : '';
    const text = `${row[4]} ${recipient}`.toLowerCase();
    const tags = row[6] ? row[6].split(',') : [];
    for (const m of list) {
      if ((m.tag && tags.includes(m.tag)) || m.forms.some(f => text.includes(f))) m.n++;
    }
  }
  list.sort((a, b) => b.n - a.n);
  return { key: q.toUpperCase(), list, rank };
}

// "artificial intelligence" -> "Artificial Intelligence", for a heading; the
// small words stay small ("Immigration and Customs Enforcement").
const titleCase = s => (s || '').replace(/\S+/g, (w, i) =>
  i && /^(and|of|the|for|on|in|to|a|an|or|at|by)$/i.test(w) ? w.toLowerCase()
    : w[0].toUpperCase() + w.slice(1));

// The search heading: "Results for AI (Artificial Intelligence)" when the
// search is an acronym (Robin, #1461), else "Search results for "...""
function resultsHeading(query, acro) {
  return acro ? `Results for ${acro.key} (${titleCase(acro.list[0].meaning)})`
    : `Search results for “${(query || '').trim()}”`;
}

// Says what the acronym stands for and how many letters use it in that sense
// (#1448). Since #1461 a search no longer finds the acronym inside other
// words, so there is no "other" group to describe (Robin, #1461).
function acronymNote(acro, query) {
  // The heading says what it stands for; this names any other meanings, and
  // offers the spelled-out search.
  const [top, ...others] = acro.list;
  const alt = top.n && fold(top.tag || top.meaning) !== fold(query);
  if (!others.length && !alt) return null;
  return el('div', { class: 'note' },
    others.length ? el('p', {}, `${acro.key} can also stand for `,
      ...others.flatMap((m, i) => [i ? ', ' : '',
        link({ view: 'search', q: m.meaning }, null, m.meaning)]), '.') : null,
    alt ? el('p', { class: 'small' }, 'Or search for ',
      link({ view: 'search', q: top.tag || top.meaning }, null, top.tag || top.meaning), ' itself.') : null);
}

// --------------------------------------------------------- sort & grouping
//
// #1518: the "Letters" panel can be sorted by Relevance (today's order,
// unchanged), Date, Congressional Member or Topic. Member and Topic also
// GROUP the results, under a heading per member or per topic; a letter
// carrying several topic tags is shown under every one of them, not just
// the first (the "Other" bucket catches letters with none at all).
//
// The acronym case is #1518's own example: searching "AI" groups AI, then
// artificial intelligence, then SI, then super intelligence, because
// vocabulary/acronyms.csv gives AI and SI the same tag ("Artificial
// intelligence", #1448). acronymGroups() finds any OTHER acronym sharing a
// tag with the searched one; classifyForAcronym() then splits each
// acronym's own letters into "uses the acronym literally" and "spells the
// meaning out", in that order, before the generic topic grouping picks up
// whatever is left.

// "literal" (the acronym itself, as a word) or "spelled" (its meaning,
// spelled out), or null if the text names neither. Deliberately NOT
// `entry`'s `forms` or `tag`: acronyms.csv lists AI's forms as including
// "superintelligence" and friends (so a search for AI also surfaces
// superintelligence letters, and both carry the same tag) — exactly the
// overlap that would otherwise swallow every SI letter into AI's own
// groups before SI's turn. Only each acronym's own literal key and its own
// `meaning` text are its own for grouping; the shared tag is handled
// separately, as a fallback to the searched acronym (see topicGroupPlan).
function classifyForAcronym(subject, recipient, entry) {
  const text = `${subject || ''} ${recipient || ''}`.toLowerCase();
  const word = new RegExp(`(^|[^a-z0-9])${entry.key.toLowerCase().replace('&', '\\&')}($|[^a-z0-9])`);
  if (word.test(text)) return 'literal';
  if (entry.list.some(m => m.meaning && text.includes(m.meaning.toLowerCase()))) return 'spelled';
  return null;
}

function acronymGroups(data, acro) {
  if (!acro || !data || !data.acronyms) return null;
  const ownTags = new Set(acro.list.map(m => m.tag).filter(Boolean));
  if (!ownTags.size) return null;
  const others = Object.keys(data.acronyms)
    .filter(k => k !== acro.key && data.acronyms[k].some(([, tag]) => tag && ownTags.has(tag)))
    .map(k => acronymLookup(data, k))
    .filter(Boolean)
    .sort((a, b) => (b.list[0]?.n || 0) - (a.list[0]?.n || 0) || a.key.localeCompare(b.key));
  return [acro, ...others];
}

// The full grouping plan over every hit (not just the visible slice): a
// letter can sit in more than one group here (every topic it carries), but
// is placed in at most one acronym-literal/spelled bucket, first match wins.
function topicGroupPlan(data, acro, letterHits) {
  const acroG = acronymGroups(data, acro);
  const groups = [];
  const placed = new Set();
  if (acroG) {
    const buckets = new Map(acroG.map(entry => [entry.key, { literal: [], spelled: [] }]));
    for (const h of letterHits) {
      for (const entry of acroG) {
        const cls = classifyForAcronym(h[3], h[1], entry);
        if (cls) { buckets.get(entry.key)[cls].push(h); placed.add(h); break; }
      }
    }
    // A letter tagged with the shared topic but whose own wording didn't
    // literally or spelled-out name any one acronym in the group defaults
    // to the acronym actually searched for.
    const ownTags = new Set(acro.list.map(m => m.tag).filter(Boolean));
    for (const h of letterHits) {
      if (placed.has(h)) continue;
      const tags = h[6] ? h[6].split(',') : [];
      if (tags.some(t => ownTags.has(t))) { buckets.get(acro.key).spelled.push(h); placed.add(h); }
    }
    for (const entry of acroG) {
      const { literal, spelled } = buckets.get(entry.key);
      if (literal.length) groups.push({ heading: entry.key, items: literal });
      if (spelled.length) {
        const meaning = entry.list[0] ? titleCase(entry.list[0].meaning) : entry.key;
        groups.push({ heading: meaning, items: spelled });
      }
    }
  }
  const rest = letterHits.filter(h => !placed.has(h));
  const byTag = new Map();
  const other = [];
  for (const h of rest) {
    const tags = h[6] ? h[6].split(',').filter(Boolean) : [];
    if (!tags.length) { other.push(h); continue; }
    for (const t of tags) {
      if (!byTag.has(t)) byTag.set(t, []);
      byTag.get(t).push(h);
    }
  }
  for (const [tag, items] of [...byTag.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
    groups.push({ heading: tag, items });
  }
  if (other.length) groups.push({ heading: 'Other', items: other });
  return groups;
}

// Each hit once, in the order its group plan gives it — the flat order used
// to decide what "Show more" reveals next; the groups themselves are built
// from whichever hits that slice contains (see topicGroupPlan above).
function topicFlatOrder(groupsPlan) {
  const seen = new Set();
  const order = [];
  for (const g of groupsPlan) {
    for (const h of g.items) {
      if (!seen.has(h)) { seen.add(h); order.push(h); }
    }
  }
  return order;
}

async function viewSearch(query) {
  const needle = (query || '').trim().toLowerCase();
  const runSearch = text => {
    const next = new URLSearchParams();
    next.set('view', 'search');
    next.set('q', text);
    shown = 0;
    go(next);
  };

  // A form, so Enter searches at once rather than waiting out the typing
  // delay, and then takes the visitor to the results (#1416).
  const box = el('form', {
    class: 'controls', role: 'search',
    onsubmit: e => {
      e.preventDefault();
      clearTimeout(window.__st);
      const v = $('#bigsearch').value.trim();
      const next = new URLSearchParams();
      next.set('view', 'search');
      if (v) next.set('q', v);
      shown = 0;
      history.pushState({}, '', `?${next}`);
      render().then(() => $('#sr-h')?.focus());
    },
  },
    el('input', {
      type: 'search', value: query || '', id: 'bigsearch',
      'aria-label': 'Search letters',
      placeholder: 'Search letters — a topic, an agency, a member’s name',
      oninput: e => {
        const v = e.target.value;
        clearTimeout(window.__st);
        window.__st = setTimeout(() => {
          const next = params();
          if (v) next.set('q', v); else next.delete('q');
          history.replaceState({}, '', `?${next}`);
          render().then(() => {
            const b = $('#bigsearch');
            if (b) { b.focus(); b.setSelectionRange(b.value.length, b.value.length); }
          });
        }, 220);
      },
    }),
    el('button', { type: 'submit', class: 'go' }, 'Search'));

  // A dedicated search criterion for caucuses and committees (#1913), rather
  // than requiring a visitor to already know the exact name to type: the
  // same committee/caucus labels build_site.py tags onto letters' "topics"
  // column (#2324), offered as a plain list to choose from. Picking one runs
  // the same search a topic chip's own link does.
  const committeeCaucusOptions = INDEX.committees_caucuses || [];
  const committeeFacet = committeeCaucusOptions.length
    ? el('div', { class: 'controls' },
        el('label', { class: 'small', for: 'cc-select' }, 'Caucus or committee: '),
        el('select', {
          id: 'cc-select',
          'aria-label': 'Search by caucus or committee',
          onchange: e => { if (e.target.value) runSearch(e.target.value); },
        },
          el('option', { value: '' }, 'Choose one…'),
          ...committeeCaucusOptions.map(([name, n]) =>
            el('option', { value: name }, `${name} (${num(n)})`))))
    : null;

  if (!needle) {
    const picks = (INDEX.topics || []).slice(0, 18).map(([t]) => t);
    return el('div', {}, box, committeeFacet,
      el('h1', { class: 'hero' }, 'What are you looking for?'),
      el('p', { class: 'sub' },
        'Search ', el('b', {}, num(INDEX.letters)),
        ' letters by topic, by the agency they were sent to, or by who wrote them.'),
      picks.length
        ? el('div', { class: 'panel' },
          el('h3', {}, 'Try one of these'),
          el('div', { class: 'controls' },
            // .pill, not .chip: these were already buttons and nobody could
            // tell, because .chip is the label style used for topic tags.
            ...picks.map(t => el('button', {
              class: 'pill', type: 'button',
              title: `Search for ${t}`,
              onclick: () => runSearch(t),
            }, t))))
        : null,
      el('div', { class: 'panel' },
        el('h3', {}, 'Or browse instead'),
        el('p', { class: 'small' },
          link({ view: 'members' }, null, 'By member of Congress'), ' · ',
          link({ view: 'recipients' }, null, 'By who the letters went to'), ' · ',
          link({ view: 'timeline' }, null, 'By year'))));
  }

  // A name or description matches a search term as a whole word, not a
  // substring: "ai" is not inside Daines, Kaine or McCain, any more than
  // "Robin" is named "Bin" (#1461). wordMatch() also treats "A.I." as "ai".
  const nameHits = MEMBERS.filter(m => wordMatch(m.name, query));

  const loaded = await loadSearch();
  const data = loaded && !loaded.failed ? loaded : null;
  const failed = loaded && loaded.failed;
  // Other names for members, from the vocabulary: "Bernie Sanders" (#1449).
  if (data) {
    for (const m of membersNamed(data, query)) {
      if (!nameHits.includes(m)) nameHits.push(m);
    }
  }
  const acro = acronymOf(data, query);

  // Shortcuts to a recipient's own page, counted over EVERY recipient rather
  // than the 200 the totals list carries. 3,970 of the 4,170 are outside that
  // list, so searching for one of them found its letters — search has always
  // matched the full list — but never offered the page they sit on.
  const recipientHits = [];
  if (data) {
    const tally = new Map();
    const r = name => (acro ? acro.rank(name, '', '') : 2);
    for (const row of data.rows) {
      if (row[1] < 0) continue;
      const name = data.recipients[row[1]];
      // An acronym also finds the recipients that spell it out: "va" finds
      // the Department of Veterans Affairs.
      if (!wordMatch(name, query) && r(name) === 2) continue;
      tally.set(name, (tally.get(name) || 0) + 1);
    }
    // For an acronym, recipients that are what it stands for come first:
    // "ai" is inside Department of Veterans Affairs (#1448).
    recipientHits.push(...[...tally.entries()].sort((a, b) => r(a[0]) - r(b[0]) || b[1] - a[1]));
  } else {
    recipientHits.push(...(INDEX.recipients || [])
      .filter(([name]) => wordMatch(name, query)));
  }
  const letterHits = [];
  let loose = 0;
  if (data) {
    for (const [mIdx, rIdx, year, rowIdx, subject, exact, topics] of data.rows) {
      const recipient = rIdx >= 0 ? data.recipients[rIdx] : '';
      // Topics are matched too, so "FEMA" finds a letter whose description
      // never says FEMA but which the vocabulary tagged as being about it.
      const hit = wordMatch(subject, query)
          || wordMatch(recipient, query)
          || wordMatch(topics || '', query);
      // An acronym also finds the letters that spell it out, and the cap
      // applies only to the loose matches, so it can never cut off the
      // letters that use it ("ai" is inside 4,309 descriptions).
      const rank = acro ? acro.rank(subject, recipient, topics || '') : 2;
      if (hit || rank < 2) {
        if (rank === 2 && loose >= 4000) continue;
        if (rank === 2) loose++;
        letterHits.push([data.members[mIdx], recipient, year, subject, exact,
                         rowIdx, topics || '', rank]);
        if (!acro && letterHits.length >= 4000) break;
      }
    }
  }
  // Letters whose description matches come before those matched only by
  // recipient or topic tag (#1416), after the acronym's own ranking (#1448).
  const bySubject = h => (h[3].toLowerCase().includes(needle) ? 0 : 1);
  letterHits.sort((a, b) => a[7] - b[7] || bySubject(a) - bySubject(b)
    || (b[2] || 0) - (a[2] || 0) || (b[4] - a[4]));

  // Sort & grouping controls (#1518). Relevance is the order above,
  // unchanged. The others re-order (and, for Topic, re-group) the full
  // array before the "Show more" slice below, so paging in more results
  // still lands in the right place rather than just growing a flat list.
  const sort = params().get('sort') || 'relevance';
  const topicPlan = sort === 'topic' ? topicGroupPlan(data, acro, letterHits) : null;
  const orderedHits = sort === 'date'
    ? [...letterHits].sort((a, b) => (b[2] || 0) - (a[2] || 0) || (b[4] ? 1 : 0) - (a[4] ? 1 : 0))
    : sort === 'member'
      ? [...letterHits].sort((a, b) => {
        const ma = byId.get(a[0]), mb = byId.get(b[0]);
        return (ma?.last || '').localeCompare(mb?.last || '') || (ma?.name || '').localeCompare(mb?.name || '');
      })
      : sort === 'topic'
        ? topicFlatOrder(topicPlan)
        : letterHits;

  const limit = shown || 60;
  const visible = orderedHits.slice(0, limit);

  // The index stores a pointer rather than the letter's URL, which is by far
  // its longest field. Resolving it means loading the member files for the
  // results actually on screen — a few dozen small files, already cached if
  // the visitor has opened any of those members.
  const needed = [...new Set(visible.map(h => h[0]))];
  const files = new Map();
  await Promise.all(needed.map(async id => {
    files.set(id, await lettersOf(id).catch(() => []));
  }));

  const letterOf = (mid, rowIdx) => {
    const rows = files.get(mid);
    return rows && rows[rowIdx] ? rows[rowIdx] : null;
  };

  // One table, used both for the plain list (Relevance/Date) and for each
  // group's mini-table (Member/Topic) — the Member column is redundant and
  // dropped inside a Member group (#1518).
  const lettersTable = (rows, showMember = true) => el('table', { class: 'letters' },
    el('thead', {}, el('tr', {},
      el('th', {}, 'Year'), showMember ? el('th', {}, 'Member') : null,
      el('th', {}, 'Sent to'), el('th', {}, 'Scope of letter'), el('th', {}, ''))),
    el('tbody', {}, ...rows.map(([mid, recipient, year, subject, exact, rowIdx, topics]) => {
      const m = byId.get(mid);
      const row = letterOf(mid, rowIdx);
      const href = row ? waybackUrl(row) : null;
      return el('tr', {},
        el('td', { class: 'wh' },
          year ? (exact ? String(year) : `by ${year}`) : '—'),
        showMember ? el('td', { class: 'who' }, m ? link({ member: mid }, null, m.name) : '—') : null,
        el('td', { class: 'who' }, recipient
          ? link({ to: recipient }, null, recipient)
          : el('span', { class: 'faint' }, 'not named')),
        el('td', { class: 'sub2' },
          href
            ? el('a', { href, target: '_blank', rel: 'noopener' },
              subject || 'Open this letter')
            : (subject || el('span', { class: 'faint' }, '—')),
          topics
            ? el('span', { class: 'topics' },
              topics.split(',').filter(Boolean).map(t =>
                link({ view: 'search', q: t }, 'topic', t)))
            : null),
        el('td', {}, href
          ? el('a', { href, target: '_blank', rel: 'noopener', class: 'small' },
            row && get(row, 'kind') === 'pdf' ? 'Read it' : 'Open')
          : null));
    })));

  // Member and Topic group the visible slice into headed sub-tables
  // (#1518); Relevance and Date stay a single flat table.
  let lettersBody;
  if (sort === 'member') {
    const byMid = new Map();
    for (const h of visible) {
      if (!byMid.has(h[0])) byMid.set(h[0], []);
      byMid.get(h[0]).push(h);
    }
    const groups = [...byMid.entries()]
      .map(([mid, items]) => ({ mid, name: byId.get(mid)?.name || 'Unknown', items }))
      .sort((a, b) => {
        const ma = byId.get(a.mid), mb = byId.get(b.mid);
        return (ma?.last || '').localeCompare(mb?.last || '') || a.name.localeCompare(b.name);
      });
    lettersBody = groups.flatMap(g => [
      el('h3', {}, link({ member: g.mid }, null, g.name),
        ' ', el('span', { class: 'faint' }, `(${num(g.items.length)})`)),
      lettersTable(g.items, false),
    ]);
  } else if (sort === 'topic') {
    const visibleSet = new Set(visible);
    const groups = topicPlan
      .map(g => ({ heading: g.heading, items: g.items.filter(h => visibleSet.has(h)) }))
      .filter(g => g.items.length);
    lettersBody = groups.flatMap(g => [
      el('h3', {}, g.heading === 'Other' ? 'Other' : link({ view: 'search', q: g.heading }, null, g.heading),
        ' ', el('span', { class: 'faint' }, `(${num(g.items.length)})`)),
      lettersTable(g.items),
    ]);
  } else {
    lettersBody = [lettersTable(visible)];
  }

  const sortControl = el('div', { class: 'controls' },
    el('select', {
      'aria-label': 'Sort by', 'data-key': 'sort',
      onchange: e => {
        const next = params();
        if (e.target.value === 'relevance') next.delete('sort'); else next.set('sort', e.target.value);
        go(next, true);
      },
    },
      el('option', { value: 'relevance', selected: sort === 'relevance' }, 'Relevance'),
      el('option', { value: 'date', selected: sort === 'date' }, 'Date'),
      el('option', { value: 'member', selected: sort === 'member' }, 'Congressional Member'),
      el('option', { value: 'topic', selected: sort === 'topic' }, 'Topic')));

  // Only worth the work, and only worth the visitor's attention, when the
  // search came back thin.
  const suggestion = data && letterHits.length < 5 && !nameHits.length
    ? didYouMean(data, query) : null;

  // Topics the search names (#1416): tags in this Congress's vocabulary whose
  // name, or another word for them, contains the query.
  // Whole words only (#1461), plus what an acronym stands for.
  const meant = new Set((acro ? acro.list : []).flatMap(m => [m.tag, m.meaning]).filter(Boolean).map(fold));
  const isIt = e => fold(e.tag) === fold(query) || meant.has(fold(e.tag)) || (e.name && meant.has(fold(e.name)));
  const topicHits = data && fold(query).length >= 2 ? vocabOf(data).entries
    .filter(e => e.count && (isIt(e) || [e.tag, e.name, ...e.forms].some(f => f && topicMatch(f, query))))
    .sort((a, b) => (isIt(b) ? 1 : 0) - (isIt(a) ? 1 : 0) || b.count - a.count)
    : [];
  // The vocabulary browser is on the home page; the footer's link to it is
  // already addressed for this account by the build and publish scripts.
  const browseTopics = () => {
    const home = document.querySelector('a.home');
    return home ? el('a', { href: home.getAttribute('href') }, 'Browse all topics') : null;
  };
  const topicsPanel = topicHits.length
    ? el('div', { class: 'panel', id: 'sr-topics' }, el('h2', { class: 'panel-h' }, 'Topics'),
      el('div', { class: 'controls' }, ...topicHits.slice(0, 16).map(e =>
        link({ view: 'search', q: e.tag }, 'pill', e.tag, el('span', { class: 'faint' }, ` ${num(e.count)}`)))),
      el('p', { class: 'small' }, browseTopics()))
    : null;
  const membersPanel = nameHits.length
    ? el('div', { class: 'panel', id: 'sr-members' }, el('h2', { class: 'panel-h' }, 'Members'),
      el('div', { class: 'grid' }, ...nameHits.slice(0, 9).map(m =>
        link({ member: m.id }, 'card',
          el('span', { class: 'top' }, el('span', { class: 'nm' }, m.name),
            el('span', { class: 'ct tab' }, num(m.letters))),
          el('span', { class: 'meta' }, memberBadges(m))))))
    : null;
  const lettersPanel = letterHits.length
    ? el('div', { class: 'panel', id: 'sr-letters' }, el('h2', { class: 'panel-h' }, 'Letters'),
      sortControl, ...lettersBody,
      letterHits.length > limit
        ? el('button', { class: 'more', onclick: () => { shown = limit + 120; render(); } },
          `Show more — ${num(letterHits.length - limit)} more letters`)
        : null)
    : null;
  const sentPanel = recipientHits.length
    ? el('div', { class: 'panel', id: 'sr-to' }, el('h2', { class: 'panel-h' }, 'Sent to'),
      rankList(recipientHits, name => link({ to: name }, null, name), 8))
    : null;
  const ftPanel = fullTextPanel(query);
  ftPanel.id = 'sr-ft';
  // Subjects first; members first when the search is someone's name (#1416).
  const nameFirst = nameHits.length > 0;
  const ordered = nameFirst
    ? [[membersPanel, 'Members', nameHits.length], [topicsPanel, 'Topics', topicHits.length]]
    : [[topicsPanel, 'Topics', topicHits.length], [membersPanel, 'Members', nameHits.length]];
  ordered.push([lettersPanel, 'Letters', letterHits.length], [sentPanel, 'Sent to', recipientHits.length],
    [ftPanel, 'In the letters’ own words', null]);
  const shownPanels = ordered.filter(([panel]) => panel);
  const jump = shownPanels.length > 1
    ? el('nav', { class: 'jump', 'aria-label': 'Search results' }, 'Jump to: ',
      ...shownPanels.flatMap(([panel, label, n], i) => [i ? ' · ' : '',
        el('a', { href: `#${panel.id}`, onclick: e => {
          e.preventDefault();
          panel.scrollIntoView({ block: 'start' });
          panel.setAttribute('tabindex', '-1');
          panel.focus({ preventScroll: true });
        } }, n === null ? label : `${label} (${num(n)})`)]),
      ...(browseTopics() ? [' · ', browseTopics()] : []))
    : null;

  const out = el('div', {}, box, committeeFacet,
    el('h1', { class: 'hero', id: 'sr-h', tabindex: '-1' }, acro ? resultsHeading(query, acro) : `“${query}”`),
    el('p', { class: 'sub' },
      data
        ? el('span', {}, el('b', {}, num(letterHits.length)), ' letters')
        : failed
          ? el('span', { class: 'red' }, 'Letter search is unavailable right now')
          : el('span', {}, 'Searching…'),
      nameHits.length ? el('span', {}, ', ', el('b', {}, num(nameHits.length)),
        nameHits.length === 1 ? ' member' : ' members') : null,
      recipientHits.length ? el('span', {}, ', ', el('b', {}, num(recipientHits.length)),
        ' written to') : null,
      '. ',
      el('span', { class: 'faint' },
        'Matches in letter descriptions come first; the text of the letters is searched under “In the letters’ own words”.')),
    suggestion
      ? el('p', { class: 'note' }, 'Did you mean ',
        ...suggestion.texts.flatMap((t, i) => [
          i ? ' or ' : '',
          el('b', {}, link({ view: 'search', q: t }, null, t))]),
        '? ', el('span', { class: 'faint' },
          `${num(suggestion.n)} ${suggestion.what}${suggestion.n === 1 ? '' : 's'}`))
      : null,
    jump,
    acro ? acronymNote(acro, query) : null,
    data ? vocabPanel(data, query, !!acro) : null,
    ...shownPanels.map(([panel]) => panel));
  if (failed) {
    out.append(el('p', { class: 'note' },
      'The search index could not be loaded, so only member and recipient names '
      + 'were searched. Browsing by '
      , link({ view: 'members' }, null, 'member'), ' or '
      , link({ view: 'recipients' }, null, 'recipient'), ' still works.'));
  }
  if (data && !letterHits.length && !nameHits.length && !recipientHits.length) {
    out.append(el('div', { class: 'empty' },
      el('p', {}, `Nothing matched “${query}”.`),
      el('p', { class: 'small' },
        'Try a broader word, or ',
        link({ view: 'search' }, null, 'start from a suggestion'), '.')));
  }
  return out;
}

function viewAbout() {
  const k = INDEX.congress || {};
  return el('div', { class: 'prose' },
    el('h1', { class: 'hero' }, 'About these letters'),

    el('p', {}, `Letters that members of the ${k.ordinal || '119th'} Congress published on
      their own websites — to government agencies, companies, the President and each
      other — as the Wayback Machine archived them: ${num(INDEX.letters)} letters from
      ${num(INDEX.members_with_letters)} members.`),

    el('h3', {}, 'Why the archive matters'),
    el('p', {}, `When a member of Congress leaves office, their website may not remain.
      The Wayback Machine archived these sites, so for many of these letters the archive
      is the only copy left.`),

    // Robin, #1371 (19 November 2026): explain the numbers.
    el('h3', {}, 'How the letters are counted'),
    el('p', {}, `A letter written by several members appears for each of them: every
      co-author who published it on their own website has it listed under their name, so
      the same letter can be counted more than once.`),
    el('p', {}, `A letter written to a member of Congress is included when the member
      published it on their own website. It is filed under that member, as recipient.`),
    el('p', {}, `A member's "Recipients" count is who the letters name: an agency, a
      company, the President, another member of Congress. A letter with no named
      addressee — a Dear Colleague letter, or a member's own open letter — is not
      counted there, even though it was still sent or posted somewhere.`),
    el('p', {}, `The numbers will continue to grow and change as regular harvests find
      letters the Wayback Machine has newly archived, and as letters are read and filed.`),

    el('h3', {}, 'Where the details come from'),
    el('p', {}, `Who a letter went to and what it is about come mostly from the file’s
      name, which staff write for people to read, and from the letter’s text where it can
      be read. Where a file was named something vague, the description is vague too.`),
    el('p', {}, `Dates come from the file name or the PDF where they can. Where there is
      no date, we show when the Wayback Machine first saw the file, written as
      “by March 2016”: the letter existed by then.`),

    el('h3', {}, 'What’s missing'),
    el('p', {}, `Only letters the Wayback Machine archived and we have found so far. A letter
      posted without “letter” in its file name or web address is not here yet, and letters published as web pages or
      Word files rather than PDFs are only partly here.`),
    // Robin's wording, 18 November 2026 (#1330).
    el('p', {}, `While this explorer contains letters from Congress as archived in the
      Wayback Machine, coverage is not complete. The further back in time we go, the less
      digital content was produced and saved, limiting what the Wayback Machine could
      archive.`),
    el('p', {}, `Letters from Congress is incomplete: it holds only what members published on their websites and
      what could be archived from the earliest days of the internet on. Letters in print are not included unless
      they were digitized and published on a member's website.`),

    // The data download lives here, not on the home page's cards (EXPLORERS.md,
    // 2026-11-13). export_csv.py writes it beside each explorer's index.json.
    ...(k.ordinal ? [
      el('h3', { id: 'download' }, 'Download the data'),
      el('p', {}, el('a', {
        href: `data/letters-from-congress-${k.ordinal}.csv`, download: '',
      }, `Download the ${k.ordinal} Congress data (${num(INDEX.letters)} letters, CSV)`),
        ': one row per letter, with the member, date, recipient, topics, subject and its ',
        'Wayback Machine links.'),
    ] : []),

    el('p', {}, 'Built at the Internet Archive from the Wayback Machine’s ',
      `archive of congressional websites. Updated ${INDEX.built}.`),
  );
}

// -------------------------------------------------------------------- shell

// About is reached from the footer, not from here (#1741).
const TABS = [
  ['members', 'Members'],
  ['recipients', 'Recipients'],
  ['timeline', 'Timeline'],
  ['search', 'Search'],
];

function currentView(p) {
  if (p.get('member')) return 'members';
  if (p.get('to')) return 'recipients';
  if (p.get('year')) return 'timeline';
  return p.get('view') || 'members';
}

async function render() {
  const p = params();
  const view = currentView(p);

  $('#tabs').replaceChildren(...TABS.map(([key, label]) =>
    el('button', {
      'aria-current': view === key ? 'page' : null,
      onclick: () => {
        const next = new URLSearchParams();
        if (key !== 'members') next.set('view', key);
        if (key === 'search' && p.get('q')) next.set('q', p.get('q'));
        shown = 0;
        go(next);
      },
    }, label)));

  let body;
  try {
    if (p.get('member')) body = await viewMember(p.get('member'));
    else if (p.get('to')) body = await viewRecipient(p.get('to'));
    else if (p.get('year')) body = await viewYear(p.get('year'));
    else if (view === 'recipients') body = viewRecipients();
    else if (view === 'timeline') body = viewTimeline();
    else if (view === 'search') body = await viewSearch(p.get('q'));
    else if (view === 'about') body = viewAbout();
    else body = viewMembers();
  } catch (err) {
    body = el('div', { class: 'empty' }, 'Something went wrong. ',
      el('span', { class: 'small' }, String(err.message || err)));
  }
  for (const t of body.querySelectorAll('table.letters')) {
    const wrap = el('div', { class: 'tablewrap' }); t.replaceWith(wrap); wrap.append(t);
  }
  $('#main').replaceChildren(body);

  const box = $('#q');
  if (box && view === 'search') box.value = p.get('q') || '';
  document.title = p.get('member')
    ? `${byId.get(p.get('member'))?.name || 'Member'} · Letters from Congress (2007-present)`
    : p.get('to') ? `${p.get('to')} · Letters from Congress (2007-present)`
      : '119th Congress (2025-26) · Letters from Congress (2007-present)';
}

async function boot() {
  // Revalidated rather than taken from cache. index.json is rewritten by every
  // build and carries every headline figure on the page, so a stale copy does
  // not degrade the page — it makes it state numbers that are wrong.
  const response = await fetch(INDEX_URL, { cache: 'no-cache' });
  if (!response.ok) throw new Error(`index.json: HTTP ${response.status}`);
  INDEX = await response.json();
  if (INDEX.data_base) DATA_BASE = INDEX.data_base;
  MEMBERS = INDEX.members;
  INDEX.columns.forEach((name, i) => { F[name] = i; });
  byId = new Map(MEMBERS.map(m => [m.id, m]));

  $('#topsearch').addEventListener('submit', e => {
    e.preventDefault();
    const next = new URLSearchParams();
    next.set('view', 'search');
    next.set('q', $('#q').value);
    shown = 0;
    go(next);
  });
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-view]');
    if (!a) return;
    e.preventDefault();
    const next = new URLSearchParams();
    next.set('view', a.dataset.view);
    shown = 0;
    go(next);
  });
  window.addEventListener('popstate', () => { shown = 0; render(); });
  await render();
}

boot().catch(err => {
  $('#main').replaceChildren(
    el('div', { class: 'empty' }, 'Could not load the letters. ',
      el('span', { class: 'small' }, String(err.message || err))));
});
