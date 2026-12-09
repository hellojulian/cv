"""Import the public CV as buildless HTML, with all visual assets stored locally.

Requires beautifulsoup4. Run only when deliberately replacing the current site.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy
import json
import re
import subprocess
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, Comment

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://enthusiastic-need-899014.framer.app/"
PUBLIC = "https://hellojulian.github.io/cv/"


def fetch(url):
    return subprocess.run(['curl', '--fail', '--location', '--silent', '--show-error', '--max-time', '60', url], check=True, capture_output=True).stdout


def main():
    soup = BeautifulSoup(fetch(SOURCE), "html.parser")
    # Keep the rendered layout, not Framer's hydration, editor, telemetry or badge.
    for el in soup.select('script, .__framer-badge, [id*="framer-badge"], meta[name="generator"], meta[name^="framer-"], link[rel="modulepreload"]'):
        el.decompose()
    for el in soup.find_all(string=lambda text: isinstance(text, Comment)):
        el.extract()
    for el in soup.select('[data-framer-hydrate-v2]'):
        for attr in list(el.attrs):
            if attr.startswith('data-framer-'):
                del el[attr]
    soup.html['lang'] = 'en'
    soup.select_one('meta[name="viewport"]')['content'] = 'width=device-width, initial-scale=1'
    soup.select_one('link[rel="canonical"]')['href'] = PUBLIC
    soup.select_one('meta[property="og:url"]')['content'] = PUBLIC
    for el in soup.select('[style]'):
        style = el['style']
        if re.search(r'(?:^|;)opacity:0(?:\.0*1)?(?:;|$)', style):
            style = re.sub(r'(?:^|;)opacity:[^;]+', ';opacity:1', style)
            style = re.sub(r'(?<!-)transform:[^;]+', 'transform:none', style)
            el['style'] = style.lstrip(';')
        el.attrs.pop('data-framer-cursor', None)

    # The source contains unfinished mobile social links to a template checkout.
    mobile_social = soup.select_one('[data-framer-name="Social Icons (New)"]')
    if mobile_social:
        mobile_social.clear()
        for link in soup.select('[data-framer-name="Social Icons"] a'):
            wrapper = soup.new_tag('div')
            wrapper['class'] = 'cv-social-link'
            wrapper.append(copy.deepcopy(link))
            mobile_social.append(wrapper)

    projects = {
        'Daydreamer': 'daydreamer',
        'Vivid Studio': 'vivid-studio',
        'Vivid Flow': 'vivid-flow',
    }
    for link in soup.select('#projects a'):
        for name, slug in projects.items():
            if name in link.get_text():
                link['href'] = f'https://studiohola.au/work/{slug}#hero'
                link['target'] = '_blank'
                break
    for link in soup.select('a'):
        text = link.get_text(' ', strip=True)
        if link.get('href') == 'mailto:hey@henrywalker.com':
            link['href'] = 'mailto:hi@studiohola.au'
        if text == 'studiohola.au':
            link['href'] = 'https://studiohola.au'
        if text == 'Download CV':
            link['href'] = './assets/jules-conway-cv.pdf'
            link['download'] = 'Jules-Conway-CV.pdf'
            link['aria-label'] = 'Download CV (PDF)'
            link.attrs.pop('target', None)
        if link.get('target') == '_blank':
            link['rel'] = 'noopener noreferrer'
        if not text:
            label = link.get('data-framer-name', '')
            if link.get('href', '').startswith('./#'):
                label = link['href'].split('#')[1].title()
            if label:
                link['aria-label'] = label
                link['title'] = label
    for img in soup.select('img'):
        img.attrs.pop('srcset', None)
        img.attrs.pop('sizes', None)
    # Preserve the owner's replacement artwork when refreshing Framer content.
    for img in soup.select('#projects a[href*="/work/daydreamer"] .framer-y5wng3 img'):
        img['src'] = './assets/daydreamer-ipad-dark.jpg'
        img['width'], img['height'] = '3000', '2129'
        img['alt'] = 'Daydreamer holiday planner in dark mode on an iPad'
    soup.select_one('aside img')['alt'] = 'Jules Conway'

    # Replace the desktop carousel's oversized invisible click surfaces/masks
    # with native scrolling and CSS edge fades defined in site.css.
    for el in soup.select('.framer-1q3g4sg, .framer-fcp4ur, #projects > [data-framer-name="Mask"], #projects > [data-framer-name="Blur Gradient (Left)"]'):
        el.decompose()
    carousel = soup.select_one('.framer-VWxRh')
    carousel['role'] = 'region'
    carousel['aria-label'] = 'Recent projects'
    track = soup.select_one('.framer-13nnoaa')
    track['id'] = 'project-carousel'
    track['tabindex'] = '0'
    track['aria-label'] = 'Scroll recent projects'
    controls = soup.new_tag('div', attrs={'class': 'cv-carousel-controls'})
    for direction, label in [('previous', 'Previous project'), ('next', 'Next project')]:
        button = soup.new_tag('button', attrs={'type': 'button', 'data-direction': direction, 'aria-label': label, 'aria-controls': 'project-carousel', 'title': label})
        # Official Lucide chevrons; licence retained in assets/lucide-LICENSE.txt.
        icon = soup.new_tag('svg', attrs={'xmlns': 'http://www.w3.org/2000/svg', 'class': 'lucide lucide-chevron-left' if direction == 'previous' else 'lucide lucide-chevron-right', 'width': '24', 'height': '24', 'viewBox': '0 0 24 24', 'fill': 'none', 'stroke': 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'aria-hidden': 'true', 'focusable': 'false'})
        icon.append(soup.new_tag('path', attrs={'d': 'm15 18-6-6 6-6' if direction == 'previous' else 'm9 18 6-6-6-6'}))
        button.append(icon)
        controls.append(button)
    carousel.append(controls)

    css = '\n'.join(tag.get_text() for tag in soup.select('style'))
    for tag in soup.select('style'):
        tag.decompose()
    stylesheet = soup.new_tag('link', attrs={'rel': 'stylesheet', 'href': './styles.css'})
    soup.head.append(stylesheet)
    override = soup.new_tag('link', attrs={'rel': 'stylesheet', 'href': './site.css?v=4'})
    soup.head.append(override)
    script = soup.new_tag('script', attrs={'src': './site.js?v=3', 'defer': ''})
    soup.head.append(script)

    html = str(soup)
    # HTML parsers lowercase SVG names; restore their case-sensitive spelling.
    for before, after in [('viewbox=', 'viewBox='), ('clippath', 'clipPath'), ('lineargradient', 'linearGradient'), ('gradientunits=', 'gradientUnits=')]:
        html = html.replace(before, after)
    urls = sorted(set(re.findall(r'https://framerusercontent\.com/[^\s"\'<>\)]+', html + css)))
    (ROOT / 'assets').mkdir(exist_ok=True)

    def download(url):
        path = urlsplit(url).path
        filename = path.rsplit('/', 1)[-1]
        local = './assets/' + filename
        # Source photographs are up to 8543 px. 2048 px retains retina quality.
        request_url = url.replace('&amp;', '&')
        if '/images/' in path and not path.endswith('.svg'):
            request_url += ('&' if '?' in request_url else '?') + 'scale-down-to=2048'
        output = ROOT / 'assets' / filename
        output.write_bytes(fetch(request_url))
        return url, local

    with ThreadPoolExecutor(max_workers=8) as pool:
        replacements = list(pool.map(download, urls))
    for remote, local in sorted(replacements, key=lambda pair: -len(pair[0])):
        html = html.replace(remote, local)
        css = css.replace(remote, local)
    for property_name in ['og:image', 'twitter:image']:
        # Social previews require absolute URLs, while browser assets are relative.
        html = re.sub(r'(content=")\./assets/([^"\n]+)("[^>]*(?:property|name)="' + property_name + r'")', r'\g<1>' + PUBLIC + r'assets/\2\3', html)
    (ROOT / 'index.html').write_text(html)
    (ROOT / 'styles.css').write_text(css)
    print(json.dumps({'local_assets': len(replacements), 'html_bytes': len(html), 'css_bytes': len(css)}))


if __name__ == '__main__':
    main()
