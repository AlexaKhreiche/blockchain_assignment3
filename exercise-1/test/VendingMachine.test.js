const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("VendingMachine", function () {
  let vendingMachine;
  let owner;
  let buyer;
  let otherUser;

  beforeEach(async function () {
    [owner, buyer, otherUser] = await ethers.getSigners();

    const VendingMachine = await ethers.getContractFactory("VendingMachine");
    vendingMachine = await VendingMachine.deploy();
    await vendingMachine.waitForDeployment();
  });

  it("should allow a successful purchase", async function () {
    const product = await vendingMachine.getProduct(0);
    const price = product[2];

    await expect(
      vendingMachine.connect(buyer).buyProduct(0, 2, { value: price * 2n })
    ).to.emit(vendingMachine, "ProductPurchased");
  });

  it("should fail when payment is insufficient", async function () {
    const product = await vendingMachine.getProduct(1);
    const price = product[2];

    await expect(
      vendingMachine.connect(buyer).buyProduct(1, 2, { value: price })
    ).to.be.revertedWith("Incorrect payment amount");
  });

  it("should fail when stock is unavailable", async function () {
    const product = await vendingMachine.getProduct(2);
    const stock = product[3];
    const price = product[2];

    await expect(
      vendingMachine.connect(buyer).buyProduct(2, stock + 1n, {
        value: price * (stock + 1n),
      })
    ).to.be.revertedWith("Not enough stock");
  });

  it("should fail when non-admin tries to restock", async function () {
    await expect(
      vendingMachine.connect(buyer).restockProduct(0, 5)
    ).to.be.revertedWith("Only admin can perform this action");
  });

  it("should update stock and ownership after successful purchase", async function () {
    const beforeProduct = await vendingMachine.getProduct(0);
    const beforeStock = beforeProduct[3];
    const price = beforeProduct[2];

    await vendingMachine.connect(buyer).buyProduct(0, 3, {
      value: price * 3n,
    });

    const afterProduct = await vendingMachine.getProduct(0);
    const afterStock = afterProduct[3];
    const owned = await vendingMachine.getOwnedQuantity(buyer.address, 0);

    expect(afterStock).to.equal(beforeStock - 3n);
    expect(owned).to.equal(3n);
  });

  it("should allow admin to restock", async function () {
    const beforeProduct = await vendingMachine.getProduct(1);
    const beforeStock = beforeProduct[3];

    await expect(vendingMachine.connect(owner).restockProduct(1, 4))
      .to.emit(vendingMachine, "ProductRestocked");

    const afterProduct = await vendingMachine.getProduct(1);
    const afterStock = afterProduct[3];

    expect(afterStock).to.equal(beforeStock + 4n);
  });
});