# Exercise 1 - Vending Machine dApp

## Overview
This project implements a vending machine dApp using:
- Solidity smart contract
- Hardhat for compilation, deployment, and testing
- Ganache as the local Ethereum-compatible blockchain
- Python web3 client for user interaction

The application allows a user to:
- view available products
- view prices and stock
- buy one or more items
- see which items they own

---

## Main design choices

### What is on-chain
The smart contract stores:
- product names
- product prices
- stock quantities
- whether a product is active
- ownership mapping: buyer address -> product id -> quantity owned
- emitted events for purchases and restocking/updates

These are on-chain because they are the trusted shared state of the application.

### What is off-chain
The Python client handles:
- wallet key input
- transaction status display
- menu and user interaction
- formatting and display logic

This is off-chain because it does not need blockchain consensus.

### Why I modeled the contract this way
I used one simple contract instead of several contracts because:
- the assignment only needs one vending machine
- it keeps the design small and readable
- it reduces unnecessary complexity

I used a `Product` struct because each product needs grouped data:
- id
- name
- price
- stock
- active status

I used `mapping(address => mapping(uint256 => uint256))` for ownership tracking because:
- each buyer may own multiple products
- each product may be purchased multiple times
- the quantity owned must be easy to query

### Security considerations
- only the admin can restock or update products
- invalid product ids are rejected
- purchases fail if stock is insufficient
- purchases fail if payment amount is incorrect
- inactive products cannot be bought
- quantity must be greater than zero

I required exact payment instead of implementing refund logic. This makes the contract simpler and avoids unnecessary payment-handling complexity.

---

## How I tested the project

I wrote automated Hardhat tests for the core smart contract logic.

### Test cases
1. successful purchase
2. failed purchase due to insufficient payment
3. failed purchase due to unavailable stock
4. failed admin check when non-admin tries to restock
5. state verification after successful purchase
6. successful restocking by admin

To run tests:

```bash
npm install
npx hardhat test

