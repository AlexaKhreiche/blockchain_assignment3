const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("TicketMarketplace", function () {
  let marketplace;
  let owner, user1, user2, user3;

  beforeEach(async function () {
    [owner, user1, user2, user3] = await ethers.getSigners();

    const TicketMarketplace = await ethers.getContractFactory("TicketMarketplace");
    marketplace = await TicketMarketplace.deploy();
    await marketplace.waitForDeployment();

    await marketplace.createEvent(
      "Concert A",
      "2026-05-01",
      ethers.parseEther("0.01"),
      3
    );

    await marketplace.createEvent(
      "Conference B",
      "2026-06-15",
      ethers.parseEther("0.02"),
      2
    );
  });

  it("should allow successful ticket purchase", async function () {
    await expect(
      marketplace.connect(user1).buyPrimaryTicket(0, {
        value: ethers.parseEther("0.01"),
      })
    ).to.emit(marketplace, "TicketPurchased");

    const ticket = await marketplace.getTicket(0);
    expect(ticket[2]).to.equal(user1.address);
  });

  it("should fail purchase when payment is wrong", async function () {
    await expect(
      marketplace.connect(user1).buyPrimaryTicket(0, {
        value: ethers.parseEther("0.005"),
      })
    ).to.be.revertedWith("Incorrect payment amount");
  });

  it("should allow successful transfer by owner", async function () {
    await marketplace.connect(user1).buyPrimaryTicket(0, {
      value: ethers.parseEther("0.01"),
    });

    await expect(
      marketplace.connect(user1).transferTicket(0, user2.address)
    ).to.emit(marketplace, "TicketTransferred");

    const ticket = await marketplace.getTicket(0);
    expect(ticket[2]).to.equal(user2.address);
  });

  it("should fail transfer by non-owner", async function () {
    await marketplace.connect(user1).buyPrimaryTicket(0, {
      value: ethers.parseEther("0.01"),
    });

    await expect(
      marketplace.connect(user2).transferTicket(0, user3.address)
    ).to.be.revertedWith("Only ticket owner can transfer");
  });

  it("should allow successful resale flow", async function () {
    await marketplace.connect(user1).buyPrimaryTicket(0, {
      value: ethers.parseEther("0.01"),
    });

    await marketplace.connect(user1).listTicketForResale(
      0,
      ethers.parseEther("0.015")
    );

    await expect(
      marketplace.connect(user2).buyResaleTicket(0, {
        value: ethers.parseEther("0.015"),
      })
    ).to.emit(marketplace, "TicketResold");

    const ticket = await marketplace.getTicket(0);
    expect(ticket[2]).to.equal(user2.address);
    expect(ticket[3]).to.equal(false);
  });

  it("should fail admin-only event creation by non-admin", async function () {
    await expect(
      marketplace.connect(user1).createEvent(
        "Hackathon",
        "2026-08-01",
        ethers.parseEther("0.01"),
        5
      )
    ).to.be.revertedWith("Only admin can perform this action");
  });

  it("should fail repeated invalid listing transition", async function () {
    await marketplace.connect(user1).buyPrimaryTicket(0, {
      value: ethers.parseEther("0.01"),
    });

    await marketplace.connect(user1).listTicketForResale(
      0,
      ethers.parseEther("0.015")
    );

    await expect(
      marketplace.connect(user1).listTicketForResale(
        0,
        ethers.parseEther("0.02")
      )
    ).to.be.revertedWith("Ticket already listed");
  });

  it("should check final ownership after purchase, transfer, resale sequence", async function () {
    await marketplace.connect(user1).buyPrimaryTicket(0, {
      value: ethers.parseEther("0.01"),
    });

    await marketplace.connect(user1).transferTicket(0, user2.address);

    await marketplace.connect(user2).listTicketForResale(
      0,
      ethers.parseEther("0.02")
    );

    await marketplace.connect(user3).buyResaleTicket(0, {
      value: ethers.parseEther("0.02"),
    });

    const ticket = await marketplace.getTicket(0);
    expect(ticket[2]).to.equal(user3.address);
  });

  it("should fail resale purchase if ticket is not listed", async function () {
    await marketplace.connect(user1).buyPrimaryTicket(0, {
      value: ethers.parseEther("0.01"),
    });

    await expect(
      marketplace.connect(user2).buyResaleTicket(0, {
        value: ethers.parseEther("0.02"),
      })
    ).to.be.revertedWith("Ticket is not listed for resale");
  });
});