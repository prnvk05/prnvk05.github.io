# Website traffic analytics

This is a **private reporting setup** for pranavkanuparthi.com, hosted on GitHub Pages.
It does not create a public visitor-count page, store raw visitor records in the
repository, or add tracking until the site owner configures Cloudflare.

## 1. What to measure

| Question | Where to look | Metric |
| --- | --- | --- |
| Is traffic increasing? | Cloudflare Web Analytics | Visits and page views, week over week |
| Which work is read? | Cloudflare, filter by Path | /work/, /blog/, /blog/stingray/, and article URLs |
| Who links to the site? | Cloudflare, Referer | Referring websites |
| What devices do readers use? | Cloudflare, Device type | Desktop versus mobile visits |
| Are pages fast? | Cloudflare, Core Web Vitals | LCP, INP, CLS, page load time |
| How are posts discovered? | Google Search Console | Search queries, clicks, impressions, CTR, position |

Cloudflare Web Analytics does **not** support custom events or UTM query string tracking
at the time of this setup. GIF plays, gallery expansions, resume downloads, and outbound
clicks are **not** counted as separate conversion events. Page views are not unique people.

## 2. Enable Cloudflare Web Analytics

1. Open https://dash.cloudflare.com/ and select **Web Analytics → Add a site**.
2. Add the hostname **pranavkanuparthi.com**. You can keep GitHub Pages as the host;
   you do not need to transfer DNS hosting or enable Cloudflare proxying.
3. On the site's **Manage site** page, get the **Web Analytics site token** from its
   JavaScript snippet. It is not your Cloudflare account API token or API key.
4. In a clone of this repository, run:

   python3 analytics/configure.py --token YOUR_PUBLIC_WEB_ANALYTICS_SITE_TOKEN

5. Rebuild the static blog using the same tokenized source template:

   python3 blog/build.py

6. Commit the changed HTML and blog builder files, then merge/publish them.
   Check a live page's source for the official Cloudflare beacon. Visit a page
   in a browser and verify page views appear in your private Cloudflare dashboard.

To preview changes without writing files:

   python3 analytics/configure.py --token YOUR_PUBLIC_WEB_ANALYTICS_SITE_TOKEN --dry-run

To remove tracking on all existing marked pages:

   python3 analytics/configure.py --disable
   python3 blog/build.py

**Avoid double counting:** If your domain is already proxied through Cloudflare
and automatic Web Analytics injection is enabled, do not also activate this manual beacon.

Tracking begins only once Cloudflare is enabled and the script is deployed.
There is no guaranteed historical backfill.

Official docs:
- https://developers.cloudflare.com/web-analytics/get-started/
- https://developers.cloudflare.com/web-analytics/faq/
- https://developers.cloudflare.com/web-analytics/data-metrics/dimensions/

## 3. Set up Google Search Console (optional but useful)

1. Open https://search.google.com/search-console/
2. Add a **Domain property** for pranavkanuparthi.com.
3. Complete DNS ownership verification using the **exact TXT record** supplied
   by Search Console at your existing DNS provider.
4. Review **Performance → Search results** for clicks, impressions, CTR,
   top queries and pages. Google Search Console is separate from visitor analytics.

Search Console data requires search visibility and Google indexing. Blocking
crawlers or setting a noindex directive can reduce or eliminate search performance
data. Choose your crawl/indexing policy deliberately.

## 4. Monthly insights checklist

Review the preceding 28 days versus the prior 28 days:

- Visits and page views trend, with week-over-week changes.
- Top five visited paths: homepage, About gallery, Work, Stingray, individual logs.
- Top referrers: direct, social, backlinks, search (where available).
- Mobile versus desktop usage and Core Web Vitals.
- Search Console top queries and posts with many impressions but low CTR.
- One concrete action: e.g., improve a weak entry page, link to a Stingray log
  from an About section, or write a follow-up article that readers are seeking.

Write a short **private** report with: period, observation, source metric,
interpretation, next action. Do not commit visitor exports, dashboards, API tokens,
or private Search Console data into this public repository.

Cloudflare's dashboard also supports optional **weekly email summaries** under
notifications. Source: https://developers.cloudflare.com/web-analytics/get-started/notifications/

## 5. Privacy and limitations

Cloudflare Web Analytics is a privacy-focused browser-based analytics system.
It may miss visitors with JavaScript disabled, restrictive browser settings,
or tracking protection. Use the trend, not exact person counts.

For in-page button, GIF, or resume-click event tracking, use a suitable
event-analytics tool separately rather than claiming Cloudflare provides it.
