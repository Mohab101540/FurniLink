# FurniLink

**See it. Place it. Love it.** An Egyptian furniture store where you place the furniture in a room before you buy it. Built with WordPress and WooCommerce.

![View in your room](deliverables/screenshots/04-view-in-your-room.png)

## Run it (Windows)

First time after cloning (downloads about 200 MB into this folder; installs nothing on your system):

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Every time after that:

```powershell
powershell -ExecutionPolicy Bypass -File start.ps1
```

| What | Where |
|---|---|
| Store | http://localhost:8080 |
| WooCommerce dashboard | http://localhost:8080/wp-admin (login is in `MERCHANT-LOGIN.txt`, created on your computer by setup) |
| Receipts and order emails | http://localhost:8025 |

Stop everything with `stop.ps1`.

## Five-minute demo

1. Home: drag the divider across the room.
2. Shop > Aldo Accent Chair > **View in your room**.
3. Choose *Green room*. Drag the chair forwards and back, turn it, change its colour. Add the sideboard.
4. **Add to cart**, open the cart, change a quantity.
5. Check out with any made-up details and place the order.
6. Open http://localhost:8025 and show the receipt.
7. Open the dashboard, WooCommerce > Orders. Change the status to Completed. (InstaPay and wallet orders start On hold until you confirm the transfer.)

## Take the assignment screenshots yourself

They are already in `deliverables/screenshots`. To retake them, log in to the dashboard and press `Win + Shift + S` on:

1. **Products > All Products** (screenshot 1: WooCommerce products)
2. **WooCommerce > Orders**, then click the order (screenshot 2: order tracking)
3. http://localhost:8025, the "Your FurniLink receipt" email (screenshot 3: digital receipt)

## Deliverables

`deliverables/` holds the report (Word and PDF), the pitch deck with speaker notes, the [grading checklist](deliverables/GRADING-CHECKLIST.md), the test results and the screenshots.

## What is simulated

- **Payment.** Cash on delivery, InstaPay and mobile wallet all create real WooCommerce orders, but no money moves. For a live store, put your InstaPay address and wallet number in WooCommerce > Settings > Payments. Cards need a Paymob or Fawry account.
- **AR.** The visualizer places furniture on a photo. It does not track a live camera. Scale is exact in the sample rooms and estimated in uploaded photos.
- **Email.** Messages are real WooCommerce emails, caught by a local inbox so nothing leaves your computer.

## Credits

Six furniture models, props, textures and lighting are CC0 from [Poly Haven](https://polyhaven.com). The sofa, dining table and rooms were modelled for this project in Blender. Typeface: Familjen Grotesk (OFL).