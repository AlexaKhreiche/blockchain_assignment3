# Exercise 2 - Web2 and Web3 Ticket Booking and Resale App

## Overview
This project implements the same ticket booking and resale application twice:

1. **Web2 version**
   - Python terminal client
   - SQLite persistent storage
   - Centralized ownership and resale management

2. **Web3 version**
   - Solidity smart contract
   - Hardhat + Ganache deployment and testing
   - Python web3 client interacting with the contract

The same terminal client structure is reused for both versions.

---

## Main design choices

### Core app model
The application supports:
- event creation
- primary ticket purchase
- ticket ownership tracking
- ticket transfer
- ticket resale

This model was chosen because it clearly shows the difference between centralized state management and blockchain-based state management.

### What is on-chain in the web3 version
The smart contract stores:
- event information
- ticket ownership
- resale listing state
- purchase, transfer, and resale state
- admin permissions

These are on-chain because they represent the trusted state of the decentralized application.

### What is off-chain in the web3 version
The Python client handles:
- user interaction
- wallet input
- menu logic
- transaction display
- formatting

This remains off-chain because it does not require consensus.

### What is stored in the web2 version
The SQLite database stores:
- users
- events
- tickets
- resale status

In the web2 version, trust depends on the application backend and database.

### Why I reused one client structure
The assignment requires comparing the same app in both web2 and web3 form. Reusing one client structure makes the comparison cleaner and keeps the user flow consistent across both versions.

### Security considerations in the web3 version
- only the admin can create or update events
- invalid event and ticket ids are rejected
- payment must match the required price exactly
- only ticket owners can transfer or list tickets
- listed tickets cannot be transferred until resale is cancelled
- resale state resets after a successful resale

These validations prevent invalid state transitions and unauthorized actions.

---

## How I tested the project

### Web3 tests
I wrote Hardhat tests covering:
1. successful ticket purchase
2. failed purchase with incorrect payment
3. successful transfer
4. failed transfer by non-owner
5. successful resale flow
6. failed admin-only action by non-admin
7. invalid repeated resale listing transition
8. final ownership after a sequence of actions
9. failed resale purchase when ticket is not listed

Run tests with:

```bash
npm install
npx hardhat test