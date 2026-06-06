from bs4.element import Tag
from playwright.sync_api import sync_playwright
import time
from bs4 import BeautifulSoup
import lxml
import pandas as pd
import base64
import plotly.graph_objects as go
import re

class parse_facebook:

    OLD_PAGE_SELECTOR = 'div.rq0escxv.l9j0dhe7.du4w35lb'
    OLD_POST_SELECTOR = 'div.rq0escxv.l9j0dhe7.du4w35lb.hybvsw6c.io0zqebd.m5lcvass.fbipl8qg.nwvqtn77.k4urcfbm.ni8dbmo4.stjgntxs.sbcfpzgs'
    POST_URL_MARKERS = ('/posts/', 'permalink.php', 'story.php', 'story_fbid', '/videos/', '/reel/')

    def go_to_page(self, page_url):
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context()
            page = context.new_page()
            try:
                page.goto(page_url, wait_until='domcontentloaded')
            except:
                print('Please, put right link')
            page.evaluate(
                '''
                var intervalID = setInterval(function () {
                var scrollingElement = (document.scrollingElement || document.body);
                scrollingElement.scrollTop = scrollingElement.scrollHeight;
                }, 200);
                ''')
            prev_height = None
            """ 
            sometime facebook show page to login 
            i make click to remove login page and continue scroll
            
            make the mouse scroll up to make program restart
            """
            try:
                page.locator("[aria-label=\"Close\"]").click(timeout=3000)
                page.mouse.wheel(0, -1000)
            except :
                pass
            while True:
                curr_height = page.evaluate('(window.innerHeight + window.scrollY)')
                if not prev_height:
                    prev_height = curr_height
                    time.sleep(10)
                elif prev_height == curr_height:
                    page.evaluate('clearInterval(intervalID)')
                    break
                else:
                    prev_height = curr_height
                    time.sleep(10)
            selector = page.query_selector('div[role="main"]') or page.query_selector(self.OLD_PAGE_SELECTOR)
            if selector is None:
                html = page.content()
            else:
                html = selector.inner_html()
            browser.close()
            return html

    def extract_data(self, html):
        # i use lxml because it is very fast
        soup = BeautifulSoup(html, 'lxml')

        # facebook don't show number fo follwers
        #followers_element = soup.select_one('a.oajrlxb2.g5ia77u1.qu0x051f.esr5mh6w.e9989ue4.r7d6kgcz.rq0escxv.nhd2j8a9.nc684nl6.p7hjln8o.kvgmc6g5.cxmmr5t8.oygrvhab.hcukyx3x.jb3vyjys.rz4wbd8a.qt6c0cv9.a8nywdso.i1ao9s8h.esuyzwwr.f1sip0of.lzcic4wl.gpro0wi8.m9osqain.lrazzd5p:first-child')
        #if followers_element is not None:
        #    followers = followers_element.get_text()
        # make all variable in list to marge lists to create DataFrame
        all_date = []
        all_react = []
        list_no_com = []
        list_no_share = []
        posts = self._find_posts(soup)
        for post in posts:
            # extract date from each post
            date = self._extract_date(post)
            all_date.append(date)
            # no of react in each post
            react, comment_no, share_no = self._extract_metrics(post)
            all_react.append(react)
            # no of comment in each post
            list_no_com.append(comment_no)
            # no of share in each post
            list_no_share.append(share_no)

        #no_posts = len(posts)
        return all_date, all_react , list_no_com, list_no_share

    def _find_posts(self, soup):
        posts = []
        seen = set()

        for post in soup.select(self.OLD_POST_SELECTOR):
            posts.append(post)
            seen.add(id(post))

        for post in soup.select('[aria-posinset], [role="article"]'):
            if id(post) in seen:
                continue
            text = post.get_text(' ', strip=True)
            has_post_url = any(
                marker in link.get('href', '')
                for link in post.select('a[href]')
                for marker in self.POST_URL_MARKERS
            )
            has_public_marker = re.search(r'(Dibagikan kepada Publik|Shared with Public)', text, re.I) is not None
            is_loading = post.select_one('[data-visualcompletion="loading-state"]') is not None
            if (has_post_url or has_public_marker) and text and not is_loading:
                posts.append(post)
                seen.add(id(post))

        return posts

    def _extract_date(self, post):
        old_date = post.select_one('span.tojvnm2t.a6sixzi8.abs2jz4q.a8s20v7p.t1p8iaqh.k5wvi7nf.q3lfd5jv.pk4s997a.bipmatt0.cebpdrjk.qowsmv63.owwhemhu.dp1hu0rb.dhp61c6y.iyyx5f41>a>span')
        if old_date is not None:
            return old_date.get_text(strip=True)

        for tag in post.select('abbr, a[aria-label], span[aria-label]'):
            label = tag.get('aria-label') or tag.get('title') or tag.get_text(' ', strip=True)
            if self._looks_like_date(label):
                return label

        for link in post.select('a[href]'):
            href = link.get('href', '')
            if any(marker in href for marker in self.POST_URL_MARKERS):
                text = link.get_text(' ', strip=True)
                if text:
                    return text[:80]

        return 'Unknown'

    def _extract_metrics(self, post):
        old_react = post.select_one('span.bzsjyuwj.ni8dbmo4.stjgntxs.ltmttdrg.gjzvkazv>span>span')
        if old_react is not None:
            react = old_react.get_text(strip=True)
            comment = self._old_metric(post, 'div.gtad4xkn:nth-child(1)')
            share = self._old_metric(post, 'div.gtad4xkn:nth-child(2)')
            return react, comment, share

        text = ' '.join(post.get_text(' ', strip=True).split())
        react = self._metric_by_label(text, ('reactions?', 'tanggapan', 'suka', 'likes?'))
        comment = self._metric_by_label(text, ('comments?', 'komentar'))
        share = self._metric_by_label(text, ('shares?', 'dibagikan', 'bagikan'))

        numbers = self._standalone_numbers(text)
        if len(numbers) >= 3:
            react = react or numbers[-3]
            comment = comment or numbers[-2]
            share = share or numbers[-1]

        return react or '0', comment or '0', share or '0'

    def _old_metric(self, post, container_selector):
        try:
            metric = post.select_one(container_selector)
            return metric.select_one('span.d2edcug0.hpfvmrgz.qv66sw1b.c1et5uql.b0tq1wua.a8c37x1j.fe6kdd0r.mau55g9w.c8b282yb.keod5gw0.nxhoafnm.aigsh9s9.d9wwppkn.hrzyx87i.jq4qci2q.a3bd9o3v.b1v8xokw.m9osqain').get_text(strip=True)
        except AttributeError:
            return '0'

    def _metric_by_label(self, text, labels):
        label_pattern = '|'.join(labels)
        before_label = re.search(r'([\d.,]+\s*(?:rb|jt|k|m)?)\s*(?:' + label_pattern + r')', text, re.I)
        if before_label:
            return before_label.group(1)

        after_label = re.search(r'(?:' + label_pattern + r')\s*([\d.,]+\s*(?:rb|jt|k|m)?)', text, re.I)
        if after_label:
            return after_label.group(1)

        return None

    def _standalone_numbers(self, text):
        ignored_words = ('pengikut', 'mengikuti', 'ulasan', 'review', 'phone', 'whatsapp')
        numbers = []
        for match in re.finditer(r'(?<![\w+])\d+(?:[.,]\d+)?(?:\s*(?:rb|jt|k|m))?(?!\w)', text, re.I):
            context = text[max(0, match.start() - 25):match.end() + 25].lower()
            if any(word in context for word in ignored_words):
                continue
            numbers.append(match.group(0))
        return numbers

    def _looks_like_date(self, text):
        if not text:
            return False
        return bool(re.search(r'\b(\d+\s*(m|h|d|w|menit|jam|hari|minggu)|jan|feb|mar|apr|mei|jun|jul|agu|sep|okt|nov|des|yesterday|today)\b', text, re.I))

    def _parse_number(self, value):
        if pd.isna(value):
            return 0
        value = str(value).replace('\xa0', ' ').strip().lower()
        match = re.search(r'(\d+(?:[.,]\d+)?)\s*(rb|jt|k|m)?', value, re.I)
        if not match:
            return 0
        number = float(match.group(1).replace(',', '.'))
        suffix = match.group(2)
        multiplier = {
            'rb': 1000,
            'k': 1000,
            'jt': 1000000,
            'm': 1000000,
        }.get(suffix, 1)
        return int(number * multiplier)

    def clean_and_create_DF(self, all_date, all_react, list_no_comm, list_no_share):
        # remove the top 2 row in each list to make all list have same length
# facebook create dummy post so we should remove this dummy posts to create true dataframe
        # this line in button give us the bummy posts
        dummy_post = len(all_react) - len(all_date)
        # remove the dummy posts
        react = all_react[dummy_post:]
        no_comm = list_no_comm[dummy_post:]
        no_share = list_no_share[dummy_post:]

        data = {'Date': all_date,'React':react, 'Comment':no_comm, 'Share':no_share}
        df = pd.DataFrame(data = data)

        #clean data
        for column in ['React', 'Comment', 'Share']:
            df[column] = df[column].apply(self._parse_number)
        return df
    def download_data_csv(self, object_to_download, download_filename, download_link_text):
        """
           Generates a link to download the given object_to_download.

           object_to_download (str, pd.DataFrame):  The object to be downloaded.
           download_filename (str): filename and extension of file. e.g. mydata.csv, some_txt_output.txt
           download_link_text (str): Text to display for download link.

           Examples:
           download_link(YOUR_DF, 'YOUR_DF.csv', 'Click here to download data!')
           download_link(YOUR_STRING, 'YOUR_STRING.txt', 'Click here to download your text!')

           """
        if isinstance(object_to_download, pd.DataFrame):
            object_to_download = object_to_download.to_csv(index=False)

            # some strings <-> bytes conversions necessary here
        b64 = base64.b64encode(object_to_download.encode()).decode()

        return f'<a href="data:file/txt;base64,{b64}" download="{download_filename}">{download_link_text}</a>'

    def visualise_data(self, df):
        # this layout for all graphs
        layout_react = go.Layout(
            plot_bgcolor="#FFF",  # Sets background color to white
            xaxis=dict(
                title='Date',
                linecolor="#BCCCDC",  # Sets color of X-axis line
                showgrid=False  # Removes X-axis grid lines
            ),
            yaxis=dict(
                title='React',
                linecolor="#BCCCDC",  # Sets color of Y-axis line
                showgrid=False,  # Removes Y-axis grid lines
            )
        )
        layout_comment = go.Layout(
            plot_bgcolor="#FFF",  # Sets background color to white
            xaxis=dict(
                title='Date',
                linecolor="#BCCCDC",  # Sets color of X-axis line
                showgrid=False  # Removes X-axis grid lines
            ),
            yaxis=dict(
                title='Comment',
                linecolor="#BCCCDC",  # Sets color of Y-axis line
                showgrid=False,  # Removes Y-axis grid lines
            )
        )

        layout_share = go.Layout(
            plot_bgcolor="#FFF",  # Sets background color to white
            xaxis=dict(
                title="Date",
                linecolor="#BCCCDC",  # Sets color of X-axis line
                showgrid=False  # Removes X-axis grid lines
            ),
            yaxis=dict(
                title='Share',
                linecolor="#BCCCDC",  # Sets color of Y-axis line
                showgrid=False,  # Removes Y-axis grid lines
            )
        )

        fig_react = go.Figure(go.Scatter(x=df["Date"], y=df["React"]),layout=layout_react)
        fig_comment = go.Figure(go.Scatter(x=df["Date"], y=df["Comment"]),layout=layout_comment)
        fig_share = go.Figure(go.Scatter(x=df["Date"], y=df["Share"]),layout=layout_share)

        return fig_react, fig_comment, fig_share
