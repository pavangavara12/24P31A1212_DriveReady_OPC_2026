
# Day 8 - DriveReady AI Workforce

## 1. Supervisor Agent

- Job: Direct requests to the correct specialist.
- Routes customer booking requests to Sales.
- Routes marketing requests to Marketing.

## 2. Marketing Agent

- Job: Create promotional content and social media drafts.
- Reads: Customer or operator message.
- Writes: post, reply.
- Never: Invent prices, discounts or services.
- Never: Publish content.

## 3. Sales and Support Agent

- Job: Interact with customers and collect moving details.
- Reads: message and previous booking details.
- Writes: reply, booking.
- Never: Save bookings without owner approval.

## 4. Owner Approval

- Job: Review booking details.
- Reads: booking.
- Writes: approved.
- Never: Automatically approve bookings.

## 5. Operations Agent

- Job: Save approved bookings and prepare invoices.
- Tool: save_booking.
- Reads: booking.
- Writes: invoice, reply.
- Never: Save a booking before owner approval.
