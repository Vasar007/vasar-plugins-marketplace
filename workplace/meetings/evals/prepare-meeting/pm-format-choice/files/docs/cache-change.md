# Cache change for the product service

The product page reads the price from the database on each request. At peak time, the database is at 85 percent load.

Options that the team talked about:

- An in-process cache with a time limit of 60 seconds.
- A shared cache server for all instances.

Open points: the time limit, the cache size, and how a price change clears the cache.
