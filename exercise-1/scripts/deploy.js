const fs = require("fs");
const path = require("path");

async function main() {
  const VendingMachine = await ethers.getContractFactory("VendingMachine");
  const vendingMachine = await VendingMachine.deploy();
  await vendingMachine.waitForDeployment();

  const address = await vendingMachine.getAddress();
  console.log("VendingMachine deployed to:", address);

  const artifactPath = path.join(
    __dirname,
    "..",
    "artifacts",
    "contracts",
    "VendingMachine.sol",
    "VendingMachine.json"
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