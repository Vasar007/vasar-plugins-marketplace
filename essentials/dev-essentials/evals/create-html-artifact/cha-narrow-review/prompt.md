---
description: A review of a small diff as an HTML page with the code and the notes beside it. The page must fit a phone, but the request does not say so. The file needs the viewport tag and a rule for a narrow screen.
tags: [create-html-artifact, route]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 40
timeout_seconds: 900
---

Render this review of pull request 42 as an HTML artifact. Show the changed code with each note next to its line. Save it as pr-42-review.html.

Pull request: "Send the monthly invoice reminder", by example-author, 2 files, +19 / -4.

File src/Billing/InvoiceReminderService.cs, changed lines:

```csharp
41  public async Task<int> SendRemindersAsync(DateOnly month, CancellationToken cancellationToken)
42  {
43      var invoices = await _repository.GetUnpaidInvoicesAsync(month, cancellationToken);
44      foreach (var invoice in invoices)
45      {
46          await _emailSender.SendAsync(invoice.Customer.Email, _templates.Render("invoice-reminder", invoice), CancellationToken.None);
47          invoice.LastReminderSentAtUtc = DateTimeOffset.UtcNow;
48      }
49      return invoices.Count;
50  }
```

File src/Billing/InvoiceRepository.cs, changed lines:

```csharp
88  public Task<List<Invoice>> GetUnpaidInvoicesAsync(DateOnly month, CancellationToken cancellationToken) =>
89      _context.Invoices.Where(invoice => invoice.Month == month && !invoice.IsPaid).ToListAsync(cancellationToken);
```

Notes:

- N1, critical, InvoiceReminderService.cs:47: The new time is never saved, so the next run sends each reminder again.
- N2, major, InvoiceReminderService.cs:46: The call ignores the cancellation token of the method.
- N3, minor, InvoiceRepository.cs:89: The query does not load Customer, so line 46 fails with a null reference.
