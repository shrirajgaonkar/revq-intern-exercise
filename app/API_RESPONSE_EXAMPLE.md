# Example API Response

`GET /api/product/1`

```json
{
  "product": {
    "name": "Yogabar Chocolate Chunk & Nuts Protein Bar",
    "brand": "Yogabar",
    "image": "https://cdn.blinkit.com/yogabar-ccn-60.jpg"
  },
  "platforms": [
    {
      "name": "Blinkit",
      "price": 75,
      "mrp": 100,
      "discount": 25,
      "availability": {
        "live": 8,
        "total": 8
      },
      "last_updated": "2026-04-28T08:30:00Z"
    },
    {
      "name": "Zepto",
      "price": 78,
      "mrp": 100,
      "discount": 22,
      "availability": {
        "live": 7,
        "total": 7
      },
      "last_updated": "2026-04-28T08:30:00Z"
    },
    {
      "name": "Swiggy Instamart",
      "price": 72,
      "mrp": 100,
      "discount": 28,
      "availability": {
        "live": 0,
        "total": 8
      },
      "last_updated": "2026-04-28T08:30:00Z"
    }
  ]
}
```
