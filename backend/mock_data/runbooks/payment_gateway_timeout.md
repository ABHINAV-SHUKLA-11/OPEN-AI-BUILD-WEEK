# Runbook: Payment Gateway Timeout

## Symptoms
- Payment processing requests timing out (>5s)
- Stripe API returning 504/timeout errors
- Customers unable to complete checkout

## Diagnosis Steps
1. Check Stripe status page: https://status.stripe.com
2. Check payment-service logs for timeout errors
3. Verify network connectivity to Stripe endpoints
4. Review recent payment-service configuration changes

## Immediate Fix
1. If Stripe is down, enable backup payment provider:
   ```bash
   kubectl set env deployment/payment-service PAYMENT_PROVIDER=backup -n production
   ```
2. If network issue, restart payment service pods:
   ```bash
   kubectl rollout restart deployment/payment-service -n production
   ```
3. Increase timeout threshold temporarily:
   ```bash
   kubectl set env deployment/payment-service STRIPE_TIMEOUT=30000 -n production
   ```

## Escalation
- Contact Stripe support if their status page shows no issues
- Notify Finance team if payment processing is down > 30 minutes
