# Campus Bulk: working assumptions

21 December 2026. **These are assumptions, not findings.** No restaurant, caterer, faculty member or accounts office was contacted. H3, H3b and H4 are still **not tested**. The prototype uses these values.

| Assumption | Base | Low to high | Confidence |
|---|---|---|---|
| **H3** Kitchen bulk price, simple meal, packed, before tax | **₹145** a head | ₹128 to ₹170 | Low to medium |
| **H3** All-in price for 65 people | **₹157** a head | ₹138 to ₹183 | Low to medium |
| **H3** What a caterer charges | **₹143** a head | ₹90 to ₹220 | Low |
| **H3b** Quiet-hours discount on the kitchen's normal bulk price | **15%** | 0 to 25% | Low |
| **H3b** Meals one kitchen can cook in a 3 to 6 pm slot | **80** | 30 to 120 | Low |
| **H3b** Notice needed | **24 hours** | 12 to 48 hours | Low to medium |
| **H4** College accepts a platform-issued invoice | **Yes, with conditions** | Yes to no | Low; the tax rule itself is well supported |

## H3: bulk price (not tested)

- **Kitchen price:** ₹170 a head is the listed price of a small thali in a pack of 5 near NMIMS [M]. Less 15% for quiet hours, that is ₹144.50, rounded to ₹145.
- **All-in for 65:** food ₹9,425 + 5% GST ₹471.25 + delivery ₹250 + 18% GST on delivery ₹45 = **₹10,191.25, or ₹156.79 a head**. The ₹250 is an unverified proxy from [G].
- **Caterer price:** the midpoint of two weak signals. One is an online listing of ₹120 a plate for canteen lunch serving Mumbai [1]. The other is ₹165, the median spend of the 37 survey respondents who mainly use caterers [S]. That is what people reported spending, not a caterer's quote. ₹90 to ₹220 is a judgement around both.
- **Result:** our price is about 10% above the assumed caterer price, inside the team's 15% limit. Against ₹165 it is 5% cheaper; against ₹120 it is **31% dearer, past the 25% stop line**.
- **If wrong:** if caterers charge under about ₹125, drop the price claim and sell the approval and billing workflow.
- **Pilot test:** get written all-in quotes for the same 65-person menu from 5 kitchens and the society's last caterer.

## H3b: quiet-hours capacity (not tested)

- **Discount:** a judgement. The nearest evidence is a volume offer, not a quiet-hours one: BOX8 lists two comfort meals at ₹359 against ₹229 each, about 22% off [M].
- **The price depends on it:** the discount must be at least about **10%** to fit ₹165 all-in. With none, the price is ₹183.
- **Capacity:** a judgement. 80 meals covers 65 people plus the 10% buffer (72), and 70 people plus the buffer (77).
- **Notice:** 24 hours matches the head-count cutoff in the idea file [F]. One Andheri hotel café's menu also asks for bulk pre-orders 24 hours ahead [2].
- **If wrong:** with no discount, drop the quiet-hours price claim. With capacity near 30, one kitchen cannot serve most events.
- **Pilot test:** ask 5 kitchens for a 1 pm and a 4:30 pm price for 65 meals, their maximum and their notice period.

## H4: platform invoice (not tested)

- **Who issues it:** for restaurant food sold through a platform, India's tax circular says the platform issues the invoice and pays the GST [3]. So a platform invoice is normal in tax terms. Whether a college accepts it is a separate question.
- **What it must show:** supplier name, address and GSTIN; serial number and date; the buyer's name, address and GSTIN if registered; description and service code; taxable value, tax rate and tax amount; signature [4].
- **Assumed conditions (judgement):** the bill is made out to the college with the society named as a reference, because a society is unlikely to have its own GSTIN; approval comes before the order; the platform may need registering as a vendor.
- **Who approves (judgement):** the faculty coordinator approves the spend; the accounts office accepts the bill.
- **If wrong:** do not promise society billing or zero personal payment.
- **Pilot test:** show one accounts office the preview and ask what it would need to pay it.
- Have an accountant check the tax treatment before launch, including the rates used here.

## Unit economics

**The existing base case still loses about ₹11,000 per campus a year** (22.5 orders of 50 people at ₹140, ₹385 contribution each, ₹20,000 campus cost) [C]. We have not changed it.

At this demo's order (₹9,675 before tax) the same formula gives about ₹570 an order. At 22.5 orders the campus **still loses about ₹7,200 a year** and needs about 35 orders to break even. The 7.7% margin is Swiggy's overall Food figure, not a bulk one. Lower campus cost through self-serve sign-up is a plan, not a result.

## Lines for the deck

> We have not yet tested restaurant prices, quiet-hours capacity or college acceptance of a platform invoice. We assume ₹157 a head all-in, which needs kitchens to cut their bulk price by at least 10% in quiet hours, and our pilot tests that first.

> Our base case loses about ₹11,000 per campus a year, so the pilot must show more orders per campus or a much lower campus cost.

## Sources

[S] team survey of 93, `survey-findings.md` and its spreadsheet · [M] saved Swiggy menus, 21 December, list prices · [F] idea file · [C], [G] the Claude Code and Gemini review folders · [1] [IndiaMART meal services, Thane](https://m.indiamart.com/city/thane/meal-services.html), asking price, tax and delivery not stated · [2] [Gallery Cafe menu](https://www.americanexpress.com/content/dam/amex/in/services/Gallery-Cafe-Menu.pdf), seen in a search summary only · [3] [CBIC Circular 167/23/2021, question 10](https://www.gstcouncil.gov.in/sites/default/files/2024-06/circular-167-2021-gst.pdf) · [4] [CBIC invoice rules](https://cbic-gst.gov.in/gst-invoice-rules.html)
