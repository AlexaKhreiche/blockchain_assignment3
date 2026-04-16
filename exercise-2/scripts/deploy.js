const fs = require("fs");
const path = require("path");

async function main() {
  const TicketMarketplace = await ethers.getContractFactory("TicketMarketplace");
  const marketplace = await TicketMarketplace.deploy();
  await marketplace.waitForDeployment();

  const address = await marketplace.getAddress();
  console.log("TicketMarketplace deployed to:", address);

  // Create two initial events after deployment
  await (await marketplace.createEvent(
    "Concert A",
    "2026-05-01",
    ethers.parseEther("0.01"),
    5
  )).wait();

  await (await marketplace.createEvent(
    "Conference B",
    "2026-06-15",
    ethers.parseEther("0.02"),
    3
  )).wait();

  console.log("Two initial events created.");

  const artifactPath = path.join(
    __dirname,
    "..",
    "artifacts",
    "contracts",
    "TicketMarketplace.sol",
    "TicketMarketplace.json"
  );

  const artifact = JSON.parse(fs.readFileSync(artifactPath, "utf8"));

  const contractInfo = {
    address: address,
    abi: artifact.abi
  };

  const outputPath = path.join(__dirname, "..", "app", "contract_info.json");
  fs.writeFileSync(outputPath, JSON.stringify(contractInfo, null, 2));

  console.log("Contract ABI and address saved to app/contract_info.json");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});