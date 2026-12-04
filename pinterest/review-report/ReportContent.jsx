import React from "react";
import { DataTable, ReportSection, RichNarrative, useDataApp } from "../../data-app-public.jsx";
const money = n => n == null ? "n.a." : n.toLocaleString("en-US", {style:"currency", currency:"USD"});
const count = n => n == null ? "n.a." : n.toLocaleString("en-US");
const productLink = (value, row) => <a className="product-review-link" href={row.url} target="_blank" rel="noopener noreferrer">{value}</a>;
export function ReportContent() {
 const { reviewedRows, appTitle, canEdit, mode, setAppTitle } = useDataApp();
 const rows = reviewedRows("products");
 const shopify = reviewedRows("shopify");
 const comparison = reviewedRows("exclusionRoas");
 return <article className="report-content product-review">
  <header className="report-hero">
   <h1 data-data-app-title contentEditable={canEdit && mode === "edit"} suppressContentEditableWarning
    onBlur={canEdit && mode === "edit" ? e => setAppTitle(e.currentTarget.textContent?.trim() || appTitle) : undefined}>{appTitle}</h1>
   <RichNarrative id="product-review:period" value="September 4–December 2, 2026. Catalog items with at least $100 of combined prospecting and retargeting spend. Product names open the storefront listing in a new tab." />
  </header>
  <ReportSection id="product-summary" title="Review summary" queryId="products" sourceRows={rows} showHeading={false}>
   <RichNarrative id="product-review:summary" value={"## Review summary\n\n**17 of the 23 items have attributed checkout value below ad cost:** $3,675.79 spent for $734.75 in value. Four of these recorded no attributed purchases, accounting for $600.17 of spend. The six higher-return items are retained for comparison.\n\n**Decision applied December 3:** 15 products were unpublished from Shopify’s Pinterest channel; Etruscan Blue silk lampas and Fasianella plaid silk were retained. Other sales channels and budgets were unchanged. The historical analysis below remains fixed to its original cutoff."} />
  </ReportSection>
  <ReportSection id="exclusion-roas-comparison" title="Historical ROAS without the 15 removed products" queryId="exclusionRoas" sourceRows={comparison}>
   <RichNarrative id="product-review:exclusion-roas" value={"Across all Pinterest campaigns, September 4–December 2 ROAS was **3.26×**. Subtracting the 15 removed products’ spend and Pinterest-attributed revenue gives **4.11×**—a **25.8% higher historical ratio**. Those products consumed 21.5% of account spend and contributed 1.3% of attributed revenue.\n\nThis is a **historical subtraction, not measured before-and-after performance**. It assumes their spend and attributed revenue disappear while all remaining results stay unchanged. It does not predict reinvestment results, prove causal improvement, or measure profit. Shopify all-channel revenue is not used in this calculation."} />
   <DataTable rows={comparison} rowKey="scenario" searchable={false} caption="Actual Pinterest account totals versus historical totals without the 15 products, September 4–December 2, 2026" columns={[
    {field:"scenario",label:"Scenario"},
    {field:"spend",label:"Ad spend",renderCell:money},
    {field:"value",label:"Pinterest-attributed revenue",renderCell:money},
    {field:"roas",label:"ROAS",renderCell:n=>n.toFixed(2)+"×"},
    {field:"spendShare",label:"Share of account spend",renderCell:n=>(n*100).toFixed(1)+"%"},
    {field:"revenueShare",label:"Share of account revenue",renderCell:n=>(n*100).toFixed(1)+"%"}
   ]} />
  </ReportSection>
  <ReportSection id="shopify-sales-summary" title="Shopify sales change the review for two products" queryId="shopify" sourceRows={shopify} showHeading={false}>
   <RichNarrative id="product-review:shopify-summary" value={"## Shopify sales change the review for two products\n\nAcross the 17 below-cost Pinterest items, Shopify recorded **$1,427.48 in full-product revenue and $140.73 in sample revenue** during September 4–December 2, against $3,675.79 of Pinterest spend. Three products had full-product purchases; the other 14 did not. These are purchases from every channel—not revenue proven to come from Pinterest.\n\n**Etruscan Blue silk lampas and Fasianella plaid silk were retained.** Lampas had $337.98 in full-product sales plus $8.98 in samples against $146.60 spend; its full-product order followed the same customer's sample order by 16 days. Fasianella had $809.94 in full-product sales plus $17.97 in samples against $125.64 spend. This supports retaining them under the agreed generous purchase criterion, not a claim of advertising profitability.\n\n**Maison d’Hermine was included in the approved removals:** four full-product orders generated $279.56 against $491.46 spend. There is genuine demand, but even crediting every sale does not cover ad cost. The other 14 were also unpublished from the Pinterest channel after review. Three of those had full-product sales earlier in 2026, shown below.\n\nNo additional purchases were found after December 2 through the December 3 morning backup. **That is less than one day of extra follow-up**, not a completed two-month purchase window. Seven custom sample lines elsewhere in the store lack reliable product mapping and cannot be confidently assigned. The 15 approved Pinterest-channel removals were applied after this analysis; these historical sales figures are unchanged."} />
  </ReportSection>
  <ReportSection id="shopify-sales-table" title="All-channel Shopify purchases for the 17 review products" queryId="shopify" sourceRows={shopify}>
   <RichNarrative id="product-review:shopify-period" value="September 4–December 2, 2026 (UTC). Revenue is net merchandise after discounts and refunds; shipping and tax are excluded. Revenue / spend is a generous demand screen, not Pinterest-attributed ROAS." />
   <DataTable rows={shopify} rowKey="rank" caption="Shopify purchases for the 17 Pinterest review products" columns={[
    {field:"rank",label:"Spend rank"},
    {field:"product",label:"Product — open listing",renderCell:productLink},
    {field:"spend",label:"Pinterest spend",renderCell:money},
    {field:"fullOrders",label:"Full-product orders",renderCell:count},
    {field:"fullRevenue",label:"Full-product revenue",renderCell:money},
    {field:"sampleOrders",label:"Sample orders",renderCell:count},
    {field:"sampleRevenue",label:"Sample revenue",renderCell:money},
    {field:"totalRevenue",label:"Total Shopify revenue",renderCell:money},
    {field:"revenueToCost",label:"Revenue / spend",renderCell:n=>n.toFixed(2)+"×"}
   ]} />
  </ReportSection>
  <ReportSection id="shopify-history-table" title="Earlier purchases and sample-to-purchase history" queryId="shopify" sourceRows={shopify}>
   <RichNarrative id="product-review:shopify-history" value="January 1–December 3 morning backup, 2026 (UTC). Six products had full-product sales year to date; 11 had none. Earlier sales show historical demand but are not credited against September–December ad spend. A sample-to-purchase sequence requires the same customer and same product, with a later, separate full-product order; it does not establish Pinterest attribution." />
   <DataTable rows={shopify} rowKey="rank" caption="Year-to-date Shopify demand and observed later purchases" columns={[
    {field:"rank",label:"Spend rank"},
    {field:"product",label:"Product — open listing",renderCell:productLink},
    {field:"ytdFullRevenue",label:"YTD full-product revenue",renderCell:money},
    {field:"ytdSampleRevenue",label:"YTD sample revenue",renderCell:money},
    {field:"latestFull",label:"Latest full-product purchase"},
    {field:"laterRevenue",label:"Revenue after Dec 2",renderCell:money},
    {field:"sequences",label:"Sample → purchase orders",renderCell:count},
    {field:"lag",label:"Sample → purchase days"}
   ]} />
  </ReportSection>
  <ReportSection id="product-ranking" title="Products ranked by ad spend" queryId="products" sourceRows={rows}>
   <DataTable rows={rows} rowKey="itemId" caption="23 catalog items ranked by combined ad spend" columns={[
    {field:"rank",label:"Rank"},
    {field:"product",label:"Product — open listing",renderCell:productLink},
    {field:"spend",label:"Ad spend",renderCell:money},
    {field:"impressions",label:"Impressions",renderCell:count},
    {field:"outboundClicks",label:"Outbound clicks",renderCell:count},
    {field:"checkouts",label:"Attributed purchases",renderCell:count},
    {field:"value",label:"Attributed value",renderCell:money},
    {field:"roas",label:"ROAS",renderCell:n=>n.toFixed(2)+"×"},
    {field:"flag",label:"Review flag"}
   ]} />
  </ReportSection>
  <ReportSection id="earlier-comparison" title="Earlier prospecting results and item IDs" queryId="products" sourceRows={rows}>
   <RichNarrative id="product-review:earlier-note" value="September 4–November 2, prospecting only. These columns are not directly comparable to combined-ad-group totals above and are not an ad-click maturity test. “n.a.” means the item was absent from the earlier top-100 capture, not zero spend or sales." />
   <DataTable rows={rows} rowKey="itemId" caption="Earlier prospecting results and Pinterest identifiers" columns={[
    {field:"rank",label:"Spend rank"},
    {field:"product",label:"Product — open listing",renderCell:productLink},
    {field:"itemId",label:"Pinterest item ID"},
    {field:"pinClicks",label:"90-day Pin clicks",renderCell:count},
    {field:"earlierSpend",label:"Earlier spend",renderCell:money},
    {field:"earlierCheckouts",label:"Earlier purchases",renderCell:count},
    {field:"earlierValue",label:"Earlier value",renderCell:money}
   ]} />
  </ReportSection>
  <ReportSection id="product-notes" title="Scope and attribution" queryId="products" sourceRows={rows} showHeading={false}>
   <RichNarrative id="product-review:notes" value={"## Scope and attribution\n\nVerified Campaign Manager top-100 item tables were inspected separately for both ad groups of Catalog sales campaign 626757012436. All 23 review items appeared in both lists. This is the $100+ high-spend cohort, not an export of the entire catalog or the separate experiment campaigns.\n\nFigures use **conversion-event dates, UTC, and 30-day click / 30-day view attribution**. Attributed purchases and value include samples and have not been reconciled to Shopify. ROAS is attributed checkout value divided by ad spend; it is not profit or proof of incremental revenue.\n\nItem-level API figures did not reconcile and were not used for these performance metrics. The source controls retain the reviewed rows and qualifications."} />
  </ReportSection>
 </article>;
}
