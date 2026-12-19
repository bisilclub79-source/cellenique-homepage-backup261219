#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Cross-Branch, SEO, Link, Asset, and i18n Validator for Cellenique Multi-Branch Builds.

Usage:
  python3 scripts/validate/validate_dist.py
  python3 scripts/validate/validate_dist.py --branch sanbon
  python3 scripts/validate/validate_dist.py --branch bangbae
"""
import argparse
import json
import pathlib
import re
import struct
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.generator.build_site import BRANCHES_DIR, DIST_DIR, discover_branches, merge_branch_context
from scripts.generator.seo_builder import resolve_origin

KO_RE = re.compile(r'[가-힣]')


def jpeg_dimensions(path):
    """Read (width, height) directly from JPEG SOF marker without external binary dependency."""
    data = path.read_bytes()
    if data[:2] != b'\xff\xd8':
        raise ValueError(f'{path} is not a valid JPEG')
    i = 2
    n = len(data)
    while i < n:
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
            continue
        seg_len = struct.unpack('>H', data[i:i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack('>HH', data[i + 3:i + 7])
            return w, h
        i += seg_len
    raise ValueError(f'Could not determine JPEG dimensions for {path}')


class HTMLAuditor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.in_script = False
        self.in_style = False
        self.in_ld = False
        self.in_csel_grid = False
        self.title = ''
        self.descriptions = []
        self.canonicals = []
        self.og_url = None
        self.og_site_name = None
        self.robots = []
        self.lds = []
        self._cur_ld = ''
        self.imgs = []
        self.anchors = []
        self.ko_strings = set()
        self.csel_count = 0
        self.csel_errors = []
        self.course_tab_count = 0
        self.has_preview_attr = False

    def handle_starttag(self, tag, attrs):
        attr_names = [k for k, _ in attrs]
        d = dict(attrs)
        if 'data-preview-only' in d or d.get('id') == 'cellenique-preview-bar':
            self.has_preview_attr = True

        if tag == 'title':
            self.in_title = True
        elif tag == 'script':
            self.in_script = True
            if d.get('type') == 'application/ld+json':
                self.in_ld = True
                self._cur_ld = ''
        elif tag == 'style':
            self.in_style = True
        elif tag == 'meta':
            name = (d.get('name') or '').lower()
            prop = (d.get('property') or '').lower()
            content = d.get('content') or ''
            if name == 'description':
                self.descriptions.append(content)
                if KO_RE.search(content):
                    self.ko_strings.add(content)
            elif name == 'robots':
                self.robots.append(content)
            elif prop == 'og:url':
                self.og_url = content
            elif prop == 'og:site_name':
                self.og_site_name = content
        elif tag == 'link':
            if (d.get('rel') or '').lower() == 'canonical':
                self.canonicals.append(d.get('href') or '')
        elif tag == 'img':
            self.imgs.append((d, 'alt' in attr_names))
            alt_val = d.get('alt') or ''
            if alt_val and KO_RE.search(alt_val):
                self.ko_strings.add(alt_val)
        elif tag == 'a':
            if 'href' in d:
                self.anchors.append(d['href'])
        elif tag == 'ul' and 'csel-grid' in (d.get('class') or '').split():
            self.in_csel_grid = True
        elif self.in_csel_grid:
            if tag == 'li' and 'csel' in (d.get('class') or '').split():
                self.csel_count += 1
                for forbidden in ('data-course', 'aria-pressed', 'aria-controls'):
                    if forbidden in d:
                        self.csel_errors.append(f'.csel <li> has forbidden attribute {forbidden}')
                if 'is-on' in (d.get('class') or '').split():
                    self.csel_errors.append('.csel <li> has forbidden active class is-on')
            elif tag == 'button':
                self.csel_errors.append('<button> found inside read-only .csel-grid')

        if tag == 'button' and d.get('role') == 'tab' and 'data-course' in d:
            self.course_tab_count += 1

        for t_attr in ('aria-label', 'title', 'data-tip', 'data-pmodal-name', 'data-pmodal-desc', 'data-pmodal-n'):
            val = d.get(t_attr) or ''
            if val and KO_RE.search(val):
                if t_attr == 'aria-label' and val.startswith('언어 선택 / Language'):
                    continue
                self.ko_strings.add(val)

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        elif tag == 'script':
            self.in_script = False
            if self.in_ld:
                self.lds.append(self._cur_ld)
                self.in_ld = False
        elif tag == 'style':
            self.in_style = False
        elif tag == 'ul' and self.in_csel_grid:
            self.in_csel_grid = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.in_ld:
            self._cur_ld += data
        elif not self.in_script and not self.in_style:
            cleaned = re.sub(r'\s+', ' ', data).strip()
            if cleaned and KO_RE.search(cleaned):
                self.ko_strings.add(cleaned)


def build_foreign_fingerprints(all_branch_Ids, target_branch_id):
    """Collect unique tokens belonging to OTHER branches that must never appear in target_branch_id."""
    target_cfg = json.loads((BRANCHES_DIR / target_branch_id / 'config.json').read_text(encoding='utf-8'))
    target_values = {
        target_cfg['name'], target_cfg['shortName'], target_cfg['enName'], target_cfg['logoBranch'],
        target_cfg['tel'], target_cfg['internationalTel'], target_cfg['email'],
        target_cfg['domain'], urlparse(target_cfg['domain']).netloc,
        target_cfg['hostingSiteId'], target_cfg['address']['street'],
        target_cfg['links']['booking'], target_cfg['links']['kakao'], target_cfg['links']['insta'],
    }

    banned = set()
    foreign_i18n_tokens = set()
    known_foreign_i18n = {
        'sanbon': ['Sanbon', 'SANBON', '산본', '山本店', '産本店', '산본천로', '한숲스포츠센터'],
        'bangbae': ['Bangbae', 'BANGBAE', '방배', '方背', '동광로', '롯데캐슬헤론'],
    }
    for other_id in all_branch_Ids:
        if other_id == target_branch_id:
            continue
        ocfg = json.loads((BRANCHES_DIR / other_id / 'config.json').read_text(encoding='utf-8'))
        candidates = [
            ocfg['name'], ocfg['shortName'], ocfg['enName'], ocfg['logoBranch'],
            ocfg['tel'], ocfg['internationalTel'], ocfg['email'],
            ocfg['domain'], urlparse(ocfg['domain']).netloc,
            ocfg['hostingSiteId'], ocfg['address']['street'], ocfg['address']['postalCode'],
            ocfg['links']['booking'], ocfg['links']['kakao'], ocfg['links']['insta'],
        ] + known_foreign_i18n.get(other_id, [])
        for tok in candidates:
            if tok and tok not in target_values:
                banned.add(tok)
        for tok in known_foreign_i18n.get(other_id, []):
            if tok not in target_values:
                foreign_i18n_tokens.add(tok)

    return sorted(banned), sorted(foreign_i18n_tokens)


def validate_branch(branch_id, all_branches):
    errors = []
    ctx = merge_branch_context(branch_id)
    cfg = ctx['config']
    feat = ctx['features']
    origin = resolve_origin(cfg)
    bdist = DIST_DIR / branch_id

    if not bdist.is_dir():
        return [f'[{branch_id}] Build output directory missing: {bdist} (run npm run build first)']

    # Check forbidden internal files in dist/<branch>/
    for leaked in bdist.rglob('*'):
        if not leaked.is_file():
            continue
        rel = leaked.relative_to(bdist)
        if leaked.suffix in ('.py', '.md') or leaked.name in ('config.json', 'prices.json', 'seo.json', 'features.json', 'package.json'):
            errors.append(f'[{branch_id}] Internal source file leaked into dist: {rel}')

    all_html = sorted(p.name for p in bdist.glob('*.html'))
    if '404.html' not in all_html:
        errors.append(f'[{branch_id}] Missing dist/{branch_id}/404.html')
    else:
        h404 = (bdist / '404.html').read_text(encoding='utf-8')
        if 'noindex, nofollow' not in h404:
            errors.append(f'[{branch_id}] 404.html missing noindex, nofollow')
        if 'rel="canonical"' in h404:
            errors.append(f'[{branch_id}] 404.html must not contain a canonical tag')

    public_html = [f for f in all_html if f != '404.html']

    expected_pages = {'index.html', 'brand.html', 'programs.html', 'about.html', 'history.html', 'location.html', 'faq.html'}
    if feat.get('homecare', True):
        expected_pages.add('homecare.html')
        expected_pages.update(line['file'] for line in ctx['products'].values())
    if feat.get('gallery', True):
        expected_pages.add('sns.html')
    if feat.get('events', True):
        expected_pages.add('event.html')
    expected_pages.update(p['file'] for p in ctx['programs'].values())

    if set(public_html) != expected_pages:
        errors.append(f'[{branch_id}] Public page set mismatch: expected={sorted(expected_pages)}, actual={public_html}')

    # Validate robots.txt & sitemap.xml
    robots_path = bdist / 'robots.txt'
    sitemap_path = bdist / 'sitemap.xml'
    if not robots_path.exists():
        errors.append(f'[{branch_id}] Missing robots.txt')
    else:
        robots_txt = robots_path.read_text(encoding='utf-8')
        expected_sm = f'Sitemap: {origin}/sitemap.xml'
        if expected_sm not in robots_txt:
            errors.append(f'[{branch_id}] robots.txt missing {expected_sm!r}')
        if '.web.app' in robots_txt or '.firebaseapp.com' in robots_txt:
            errors.append(f'[{branch_id}] robots.txt contains Firebase default domain')

    if not sitemap_path.exists():
        errors.append(f'[{branch_id}] Missing sitemap.xml')
    else:
        sm_root = ET.fromstring(sitemap_path.read_text(encoding='utf-8'))
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        sm_locs = [el.text for el in sm_root.findall('s:url/s:loc', ns)]
        if len(sm_locs) != len(set(sm_locs)):
            errors.append(f'[{branch_id}] Duplicate URLs in sitemap.xml')
        exp_locs = sorted(f'{origin}/' if f == 'index.html' else f'{origin}/{f}' for f in public_html)
        if sorted(sm_locs) != exp_locs:
            errors.append(f'[{branch_id}] sitemap.xml URLs do not match active public pages: diff={set(sm_locs) ^ set(exp_locs)}')

    # Validate 9 OG share images are 1200x630
    share_dir = bdist / 'assets/img/share'
    share_jpgs = sorted(share_dir.glob('*.jpg')) if share_dir.is_dir() else []
    if len(share_jpgs) < 9:
        errors.append(f'[{branch_id}] Expected >=9 share JPEGs in assets/img/share, got {len(share_jpgs)}')
    for sj in share_jpgs:
        w, h = jpeg_dimensions(sj)
        if (w, h) != (1200, 630):
            errors.append(f'[{branch_id}] Share image {sj.name} is {w}x{h}, expected 1200x630')

    banned_tokens, foreign_i18n_tokens = build_foreign_fingerprints(all_branches, branch_id)
    seen_titles = {}
    seen_descs = {}
    branch_ko_strings = set()

    for fname in public_html:
        raw = (bdist / fname).read_text(encoding='utf-8')
        raw_no_robots_preview = raw.replace('max-image-preview:large', '')

        # Cross-branch leak & banned domain check
        for btok in banned_tokens:
            if btok in raw:
                errors.append(f'[{branch_id}] {fname} contains foreign branch token: {btok!r}')
        for bad_dom in ('.web.app', '.firebaseapp.com', 'cellenique-preview-bar', 'data-preview-only'):
            if bad_dom in raw_no_robots_preview:
                errors.append(f'[{branch_id}] {fname} contains forbidden dev/Firebase token: {bad_dom!r}')
        if 'noindex' in raw.lower():
            errors.append(f'[{branch_id}] Public page {fname} contains noindex')

        aud = HTMLAuditor()
        aud.feed(raw)
        if aud.has_preview_attr:
            errors.append(f'[{branch_id}] {fname} contains dev preview switcher element')

        title = aud.title.strip()
        if not title:
            errors.append(f'[{branch_id}] {fname} missing <title>')
        elif title in seen_titles:
            errors.append(f'[{branch_id}] Duplicate <title> on {fname} and {seen_titles[title]}: {title!r}')
        else:
            seen_titles[title] = fname
            if KO_RE.search(title):
                branch_ko_strings.add(title)

        if len(aud.descriptions) != 1 or not aud.descriptions[0].strip():
            errors.append(f'[{branch_id}] {fname} must have exactly 1 non-empty meta description')
        else:
            desc = aud.descriptions[0].strip()
            if desc in seen_descs:
                errors.append(f'[{branch_id}] Duplicate meta description on {fname} and {seen_descs[desc]}')
            else:
                seen_descs[desc] = fname

        exp_can = f'{origin}/' if fname == 'index.html' else f'{origin}/{fname}'
        if aud.canonicals != [exp_can]:
            errors.append(f'[{branch_id}] {fname} canonical={aud.canonicals}, expected={[exp_can]}')
        if aud.og_url != exp_can:
            errors.append(f'[{branch_id}] {fname} og:url={aud.og_url!r} != canonical {exp_can!r}')
        if aud.og_site_name != cfg['name']:
            errors.append(f"[{branch_id}] {fname} og:site_name={aud.og_site_name!r} != {cfg['name']!r}")
        if aud.robots != ['index, follow, max-image-preview:large']:
            errors.append(f'[{branch_id}] {fname} unexpected meta robots: {aud.robots}')

        # Verify own branch contact links & hours
        if feat.get('phoneConsultation', True) and cfg['tel'] not in raw:
            errors.append(f"[{branch_id}] {fname} missing branch telephone {cfg['tel']}")
        if feat.get('naverBooking', True) and cfg['links']['booking'] not in raw:
            errors.append(f"[{branch_id}] {fname} missing branch Naver booking link")
        if feat.get('kakaoConsultation', True) and cfg['links']['kakao'] not in raw:
            errors.append(f"[{branch_id}] {fname} missing branch Kakao consultation link")
        if cfg['hoursSummary'] not in raw:
            errors.append(f"[{branch_id}] {fname} missing branch hoursSummary")

        # Program price & read-only .csel-grid check
        if fname in ctx['programs_by_file']:
            prog = ctx['programs_by_file'][fname]
            if aud.csel_errors:
                errors.extend(f'[{branch_id}] {fname}: {e}' for e in aud.csel_errors)
            if aud.csel_count != len(prog['courses']) or aud.course_tab_count != len(prog['courses']):
                errors.append(
                    f"[{branch_id}] {fname} course count mismatch: expected={len(prog['courses'])}, "
                    f"csel={aud.csel_count}, tabs={aud.course_tab_count}"
                )
            for c in prog['courses']:
                for p_str in c['price']:
                    if p_str not in raw:
                        errors.append(f"[{branch_id}] {fname} missing price {p_str!r} for course {c['name']!r}")

        # Event page check
        if fname == 'event.html':
            ev_lead = ctx['events']['hero']['lead']
            if ev_lead not in raw:
                errors.append(f'[{branch_id}] event.html missing branch event lead copy')

        # JSON-LD check
        if len(aud.lds) != 1:
            errors.append(f'[{branch_id}] {fname} expected 1 JSON-LD block, found {len(aud.lds)}')
        else:
            try:
                ld = json.loads(aud.lds[0])
                nodes = {n['@type']: n for n in ld.get('@graph', [])}
                salon = nodes.get('BeautySalon')
                if not salon:
                    errors.append(f'[{branch_id}] {fname} JSON-LD missing BeautySalon')
                else:
                    if salon.get('@id') != f'{origin}/#salon':
                        errors.append(f'[{branch_id}] {fname} BeautySalon @id mismatch')
                    if salon.get('name') != cfg['name']:
                        errors.append(f'[{branch_id}] {fname} BeautySalon name mismatch')
                    if salon.get('telephone') != cfg['internationalTel']:
                        errors.append(f'[{branch_id}] {fname} BeautySalon telephone mismatch')
                    if salon.get('address', {}).get('postalCode') != cfg['address']['postalCode']:
                        errors.append(f'[{branch_id}] {fname} BeautySalon postalCode mismatch')
                    if salon.get('geo', {}).get('latitude') != cfg['geo']['latitude']:
                        errors.append(f'[{branch_id}] {fname} BeautySalon geo latitude mismatch')
                    if 'hasOfferCatalog' not in salon:
                        errors.append(f'[{branch_id}] {fname} BeautySalon missing hasOfferCatalog')
                if fname != 'index.html' and 'BreadcrumbList' not in nodes:
                    errors.append(f'[{branch_id}] {fname} JSON-LD missing BreadcrumbList')
                if fname == 'faq.html' and ('FAQPage' not in nodes or not nodes['FAQPage'].get('mainEntity')):
                    errors.append(f'[{branch_id}] faq.html JSON-LD missing FAQPage mainEntity')
            except Exception as exc:
                errors.append(f'[{branch_id}] {fname} invalid JSON-LD: {exc}')

        # Images & internal links check
        for img_d, has_alt in aud.imgs:
            src = img_d.get('src') or ''
            if not has_alt:
                errors.append(f'[{branch_id}] {fname} <img> missing alt attribute: {src}')
            if not src:
                continue  # dynamic modal/lightbox placeholder <img>
            if not (img_d.get('width') and img_d.get('height')):
                errors.append(f'[{branch_id}] {fname} <img> missing width/height: {src}')
            if not src.startswith(('http://', 'https://', 'data:')):
                if not (bdist / src).exists():
                    errors.append(f'[{branch_id}] {fname} missing image asset: {src}')

        for href in aud.anchors:
            if not href or href.startswith(('http://', 'https://', 'tel:', 'mailto:', '#', 'javascript:')):
                continue
            target_file = href.split('#')[0].split('?')[0]
            if target_file and not (bdist / target_file).exists():
                errors.append(f'[{branch_id}] {fname} broken internal link: {href}')

        branch_ko_strings.update(aud.ko_strings)

    # Dynamic JS/i18n ignore tokens that are language-selector labels
    branch_ko_strings.discard('한국어')

    # Validate 4-language i18n completeness and zero cross-branch translation leak
    for lang in ('en', 'ja', 'zh', 'es'):
        i18n_path = bdist / f'assets/i18n/{lang}.json'
        if not i18n_path.exists():
            errors.append(f'[{branch_id}] Missing {i18n_path}')
            continue
        i18n_map = json.loads(i18n_path.read_text(encoding='utf-8'))
        missing_keys = sorted(k for k in branch_ko_strings if k not in i18n_map)
        if missing_keys:
            sample = ', '.join(repr(x) for x in missing_keys[:5])
            errors.append(f'[{branch_id}] i18n/{lang}.json missing {len(missing_keys)} keys (e.g. {sample})')
        for k in branch_ko_strings:
            val = i18n_map.get(k, '')
            for ftok in foreign_i18n_tokens:
                if ftok in val:
                    errors.append(f'[{branch_id}] i18n/{lang}.json translation for {k!r} contains foreign branch token {ftok!r}: {val!r}')

    print(
        f"[{branch_id}] Validated {len(public_html)} public pages, 404.html, sitemap.xml, robots.txt, "
        f"{len(share_jpgs)} OG share images (1200x630), and 4 i18n dictionaries ({len(branch_ko_strings)} Korean strings) -> "
        f"{'PASS' if not errors else f'FAIL ({len(errors)} errors)'}"
    )
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description='Validate Cellenique branch build artifacts.')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--all', action='store_true', help='Validate all branches (default)')
    group.add_argument('--branch', type=str, help='Validate a single branch')
    args = parser.parse_args(argv)

    all_branches = discover_branches()
    if args.branch:
        if args.branch not in all_branches:
            raise SystemExit(f"Unknown branch {args.branch!r}. Available: {', '.join(all_branches)}")
        targets = [args.branch]
    else:
        targets = all_branches

    all_errors = []
    for br in targets:
        all_errors.extend(validate_branch(br, all_branches))

    if all_errors:
        print('\nVALIDATION FAILED:')
        for err in all_errors:
            print(' -', err)
        sys.exit(1)

    print('All branch validation checks passed with 0 errors.')


if __name__ == '__main__':
    main()
