/**
 * Pure Markdown metadata parser for extracting Topic, Description, and Tags/Hashtags
 * from metadata markdown files (frontmatter, heading sections, fenced blocks, or inline fields).
 */

function stripBackticksAndQuotes(str) {
  let s = String(str || '').trim();
  if ((s.startsWith('`') && s.endsWith('`')) || (s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'"))) {
    s = s.slice(1, -1).trim();
  }
  return s;
}

function unwrapFencedBlock(text) {
  const match = String(text || '').match(/```[^\n]*\n([\s\S]*?)```/);
  if (match) {
    return match[1].trim();
  }
  return String(text || '').trim();
}

function normalizeTagToken(raw) {
  let t = stripBackticksAndQuotes(raw)
    .replace(/^[-*•]\s+/, '')
    .trim();
  if (!t) return '';
  t = t.replace(/^#+/, '').trim();
  if (!t) return '';
  // Collapse internal whitespace (e.g. "Personal Finance" -> "PersonalFinance")
  t = t.replace(/\s+/g, '');
  if (!t) return '';
  return `#${t}`;
}

function parseTagsFromBlock(rawBlock) {
  const unwrapped = unwrapFencedBlock(rawBlock);
  const cleaned = unwrapped.replace(/`/g, '').trim();
  if (!cleaned) return [];

  let rawParts = [];
  if (cleaned.includes(',') || cleaned.includes('\n')) {
    rawParts = cleaned.split(/[\n,]+/);
  } else if ((cleaned.match(/#/g) || []).length >= 1) {
    rawParts = cleaned.split(/\s+/);
  } else {
    rawParts = [cleaned];
  }

  const seen = new Set();
  const result = [];
  for (const part of rawParts) {
    // Handle a line containing multiple space-separated #tags
    const subParts = part.includes('#') && !part.includes(',')
      ? part.trim().split(/\s+(?=#)/)
      : [part];
    for (const sub of subParts) {
      const normalized = normalizeTagToken(sub);
      if (normalized && !seen.has(normalized.toLowerCase())) {
        seen.add(normalized.toLowerCase());
        result.push(normalized);
      }
    }
  }
  return result;
}

function parseFrontmatter(text) {
  const match = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!match) {
    return { frontmatter: {}, body: text };
  }

  const rawYaml = match[1];
  const body = text.slice(match[0].length);
  const fm = {};
  const lines = rawYaml.split(/\r?\n/);
  let currentKey = null;
  let listItems = [];

  function flushList() {
    if (currentKey && listItems.length > 0) {
      fm[currentKey] = listItems;
      listItems = [];
    }
  }

  for (const line of lines) {
    const listMatch = line.match(/^\s+-\s+(.*)$/);
    if (listMatch && currentKey) {
      listItems.push(stripBackticksAndQuotes(listMatch[1]));
      continue;
    }

    const kvMatch = line.match(/^([A-Za-z0-9_-]+)\s*:\s*(.*)$/);
    if (kvMatch) {
      flushList();
      currentKey = kvMatch[1].toLowerCase();
      const val = kvMatch[2].trim();
      if (val) {
        if (val.startsWith('[') && val.endsWith(']')) {
          fm[currentKey] = val
            .slice(1, -1)
            .split(',')
            .map((v) => stripBackticksAndQuotes(v))
            .filter(Boolean);
        } else {
          fm[currentKey] = stripBackticksAndQuotes(val);
        }
        currentKey = null;
      }
    }
  }
  flushList();

  return { frontmatter: fm, body };
}

function splitSections(markdown) {
  const lines = markdown.split(/\r?\n/);
  const sections = [];
  let current = { heading: '', level: 0, lines: [] };
  let inFence = false;

  for (const line of lines) {
    if (/^```/.test(line.trim())) {
      inFence = !inFence;
      current.lines.push(line);
      continue;
    }

    if (!inFence) {
      const hMatch = line.match(/^(#{1,4})\s+(.+?)\s*$/);
      if (hMatch) {
        sections.push({
          ...current,
          content: current.lines.join('\n').trim(),
        });
        current = {
          heading: hMatch[2].trim(),
          level: hMatch[1].length,
          lines: [],
        };
        continue;
      }
    }
    current.lines.push(line);
  }
  sections.push({
    ...current,
    content: current.lines.join('\n').trim(),
  });
  return sections;
}

function isTopicSectionHeading(sec) {
  const h = (sec.heading || '').trim();
  if (!h) return false;
  // Never treat numbered episode headers like "Tech Reels Season 1 — Topic #2" as the Topic/Title section
  if (/\btopic\s*#?\s*\d+\b/i.test(h)) return false;
  if (sec.level === 1) {
    return /^(?:topic|title|headline)(?:\s*\/\s*(?:topic|title|headline))?(?:\s+options?)?$/i.test(h);
  }
  return /\b(title|headline|topic)\b/i.test(h);
}

function stripOptionLabelPrefix(line) {
  let candidate = String(line || '').trim();
  // Strip leading bullet or numbering (e.g. "1. ", "- ", "* ")
  candidate = candidate.replace(/^(?:\d+\.|[-*•])\s+/, '').trim();
  // Strip bolded label prefix like "**Khmer (High-CTR):** " or "**Recommended (High CTR):** "
  candidate = candidate.replace(/^\*\*[^*]{1,60}:\*\*\s*/, '').trim();
  // Strip plain ASCII option/language label prefix before colon
  const plainLabelMatch = candidate.match(/^([A-Za-z0-9\s/()\-+&]{1,45})\s*:\s*(.+)$/);
  if (
    plainLabelMatch &&
    /\b(khmer|english|recommended|option|hook|ctr|title|topic|short|long|primary|alt|version|v\d+|fb|facebook|reel|youtube|tiktok|curiosity|pain|number)\b/i.test(
      plainLabelMatch[1]
    )
  ) {
    candidate = plainLabelMatch[2].trim();
  }
  return candidate;
}

function extractTopicFromSection(content) {
  if (!content) return '';
  const lines = content.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  for (const line of lines) {
    if (line === '---' || /^\|/.test(line)) continue;
    if (/^(?:[-*•]\s*)?\*{0,2}(?:folder|path|format|duration|output|outputs|voices?|audio|safe area|visual)\*{0,2}\s*:/i.test(line)) {
      continue;
    }

    const candidate = stripOptionLabelPrefix(line);
    if (!candidate) continue;

    const btMatch = candidate.match(/^`([^`]+)`$/);
    if (btMatch) return btMatch[1].trim();

    const inlineBtMatch = candidate.match(/`([^`]+)`/);
    if (inlineBtMatch && candidate.startsWith('`')) {
      return inlineBtMatch[1].trim();
    }

    return stripBackticksAndQuotes(candidate.replace(/^\*\*|\*\*$/g, '').trim());
  }
  return '';
}

function extractInlineField(text, fieldNames) {
  const pattern = new RegExp(
    `^(?:[-*]\\s*)?(?:\\*\\*)?(?:${fieldNames.join('|')})(?:\\*\\*)?\\s*:\\s*(?:\\*\\*)?\\s*(.+)$`,
    'im'
  );
  const match = text.match(pattern);
  return match ? stripBackticksAndQuotes(match[1]) : '';
}

function stripTrailingHashtagBlock(description) {
  const lines = description.split(/\r?\n/);
  const extracted = [];

  while (lines.length > 0) {
    const last = lines[lines.length - 1].trim();
    if (!last) {
      lines.pop();
      continue;
    }
    const tokens = last.split(/\s+/);
    const allHashtags = tokens.length > 0 && tokens.every((t) => /^#[^\s#]+$/.test(t));
    if (allHashtags) {
      extracted.unshift(...tokens);
      lines.pop();
    } else {
      break;
    }
  }

  return {
    cleanedDescription: lines.join('\n').trim(),
    trailingTags: extracted,
  };
}

/**
 * Parse a metadata markdown file and extract topic, description, and hashtags.
 * @param {string} markdownText
 * @returns {{ topic: string, description: string, hashtags: string, rawTags: string[], detectedFields: string[] }}
 */
export function parseMetadataMarkdown(markdownText) {
  const input = String(markdownText || '').replace(/^\uFEFF/, '');
  const { frontmatter, body } = parseFrontmatter(input);
  const sections = splitSections(body);

  let topic = '';
  let description = '';
  let rawTags = [];

  // 1. Check Frontmatter first
  const fmTopic = frontmatter.topic || frontmatter.title || frontmatter.headline;
  if (typeof fmTopic === 'string' && fmTopic.trim()) {
    topic = fmTopic.trim();
  }

  const fmDesc = frontmatter.description || frontmatter.caption || frontmatter.body;
  if (typeof fmDesc === 'string' && fmDesc.trim()) {
    description = fmDesc.trim();
  }

  const fmTags = frontmatter.tags || frontmatter.hashtags || frontmatter.keywords;
  if (Array.isArray(fmTags)) {
    rawTags = parseTagsFromBlock(fmTags.join(', '));
  } else if (typeof fmTags === 'string' && fmTags.trim()) {
    rawTags = parseTagsFromBlock(fmTags);
  }

  // 2. Check Heading Sections
  for (const sec of sections) {
    const h = sec.heading.toLowerCase();
    if (!h) continue;

    if (!topic && isTopicSectionHeading(sec)) {
      const candidate = extractTopicFromSection(sec.content);
      if (candidate) topic = candidate;
    }

    if (!description && /\b(description|caption|body)\b/.test(h)) {
      const candidate = unwrapFencedBlock(sec.content);
      if (candidate) description = candidate;
    }

    if (rawTags.length === 0 && /\b(tags?|hashtags?|keywords?)\b/.test(h)) {
      const parsed = parseTagsFromBlock(sec.content);
      if (parsed.length > 0) rawTags = parsed;
    }
  }

  // 3. Inline Key: Value fallbacks
  if (!topic) {
    topic = extractInlineField(body, ['topic', 'title', 'headline']);
  }
  if (!description) {
    description = extractInlineField(body, ['description', 'caption']);
  }
  if (rawTags.length === 0) {
    const inlineTags = extractInlineField(body, ['tags?', 'hashtags?', 'keywords?']);
    if (inlineTags) {
      rawTags = parseTagsFromBlock(inlineTags);
    }
  }

  // 4. Fallback for topic: bold line right under first H1, or the H1 heading itself
  if (!topic) {
    const h1 = sections.find((s) => s.level === 1 && s.heading);
    if (h1) {
      const boldLine = h1.content.match(/^\*\*(.+?)\*\*/m);
      if (boldLine && !/^(topic|title|description|tags?)\s*:/i.test(boldLine[1])) {
        topic = boldLine[1].trim();
      } else {
        topic = h1.heading.trim();
      }
    }
  }

  // 5. Extract trailing hashtag line from description (e.g. YouTube/FB copy-paste blocks)
  if (description) {
    const { cleanedDescription, trailingTags } = stripTrailingHashtagBlock(description);
    if (trailingTags.length > 0) {
      if (rawTags.length === 0) {
        rawTags = parseTagsFromBlock(trailingTags.join(' '));
      }
      description = cleanedDescription;
    }
  }

  const hashtags = rawTags.join(' ');
  const detectedFields = [];
  if (topic) detectedFields.push('topic');
  if (description) detectedFields.push('description');
  if (rawTags.length > 0) detectedFields.push('tags');

  return {
    topic,
    description,
    hashtags,
    rawTags,
    detectedFields,
  };
}
