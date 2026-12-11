# Grading checklist

Every item was tested in a real browser. Full log: `test-results.txt` (all 59 checks passed).

| Requirement | Where it is | Evidence |
|---|---|---|
| Home page | http://localhost:8080 | `screenshots/01-home.png` |
| About Us page | /about | Report sections 1 and 2 |
| Products list | /shop, with category and room filters | `screenshots/02-products.png` |
| Cart | /cart: quantities, remove, subtotal, total | `screenshots/05-cart.png` |
| At least five purchasable products | Eight, all in WooCommerce | `screenshots/09-woocommerce-products.png` |
| Product details | /product/aldo-accent-chair | `screenshots/03-product.png` |
| Checkout | /checkout | `screenshots/06-checkout.png` |
| AR / room visualization | /room: sample rooms, photo upload, move, turn, resize, colour, add to cart | `screenshots/04-view-in-your-room.png` |
| WooCommerce integration (screenshot 1) | Dashboard > Products | `screenshots/09-woocommerce-products.png` |
| Order tracking (screenshot 2) | Dashboard > WooCommerce > Orders | `screenshots/10-woocommerce-orders.png`, `11-woocommerce-order-detail.png` |
| Digital receipt (screenshot 3) | Emailed by WooCommerce for a genuine test order | `screenshots/08-digital-receipt.png` |
| Egyptian payment methods | Cash on delivery, InstaPay, mobile wallet; prices in EGP | `screenshots/06-checkout.png`, `07b-instapay-confirmation.png` |
| Order confirmation page | After checkout | `screenshots/07-order-confirmation.png` |
| Customer payment flow | Report section 6, deck slide 9 | |
| Merchant payment flow | Report section 7, deck slide 9 | |
| Company intro, mission, products, audience, UI/UX | Report sections 1 to 5 | |
| Responsive design | Phone, tablet, desktop | `screenshots/12-mobile-home.png`, `13-mobile-room.png` |
| Pitch, 10 minutes at most | `FurniLink-Pitch.pptx`, 11 slides, timed speaker notes (about 9 minutes) | |

## You still need to do

1. Add your names, IDs, course and instructor: report cover page and deck slide 1.
2. Rehearse once with the site running. Run `start.ps1` before class.

## Optional

Card payments need a Paymob or Fawry account. Cash on delivery, InstaPay and mobile wallet work for the demo as they are.