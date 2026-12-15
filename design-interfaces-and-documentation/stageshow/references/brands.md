# Demo symbols and product artwork

The bundled marks are generic layout examples. For a real product, use a plain text label or supply approved local artwork. Only use a symbol as a logo when you have permission to do so.

```tsx
import { BrandMark } from './kit'

<BrandMark brand="google-calendar" size={28} />
<BrandMark brand="visa" size={20} tile={false} />
<BrandMark name="Your product" src="/assets/product.svg" size={28} />
```

Use `size` for height and `width` for a wider footprint. The default tile follows the stage. For a custom image, pass an accessible `name` and a local `src`. Inspect both dark and light themes. The following keys keep the examples compatible with the registry.

| Group | `brand` values |
|---|---|
| Payments | `visa`, `mastercard`, `amex`, `discover`, `paypal`, `stripe` |
| Crypto | `bitcoin`, `ethereum`, `solana`, `usdc`, `tether` |
| Banks | `chase`, `wellsfargo`, `bankofamerica`, `barclays`, `hsbc`, `monzo`, `revolut` |
| Apps | `notion`, `gmail`, `google-calendar`, `google-docs`, `1password`, `figma`, `slack`, `github`, `linear`, `dropbox`, `google-drive`, `google-sheets`, `google-slides`, `google-meet`, `zoom`, `vercel`, `shopify` |

See `examples/brand-marks/` for light and dark layouts and [asset notes](../kit/brands/SOURCES.md) for the scope of the substitutions.
