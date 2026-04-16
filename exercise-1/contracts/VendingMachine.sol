// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract VendingMachine {
    address public owner;

    struct Product {
        uint256 id;
        string name;
        uint256 priceWei;
        uint256 stock;
        bool active;
    }

    Product[] private products;

    // buyer => productId => quantity owned
    mapping(address => mapping(uint256 => uint256)) private ownedItems;

    event ProductPurchased(
        address indexed buyer,
        uint256 indexed productId,
        string productName,
        uint256 quantity,
        uint256 totalPaid
    );

    event ProductRestocked(
        uint256 indexed productId,
        string productName,
        uint256 amountAdded,
        uint256 newStock
    );

    event ProductUpdated(
        uint256 indexed productId,
        string productName,
        uint256 newPriceWei,
        bool active
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "Only admin can perform this action");
        _;
    }

    modifier validProduct(uint256 productId) {
        require(productId < products.length, "Invalid product id");
        _;
    }

    constructor() {
        owner = msg.sender;

        products.push(Product(0, "Water", 1 ether / 1000, 10, true));   // 0.001 ETH
        products.push(Product(1, "Chips", 2 ether / 1000, 8, true));    // 0.002 ETH
        products.push(Product(2, "Soda", 3 ether / 1000, 5, true));     // 0.003 ETH
    }

    function getProductCount() external view returns (uint256) {
        return products.length;
    }

    function getProduct(uint256 productId)
        external
        view
        validProduct(productId)
        returns (
            uint256 id,
            string memory name,
            uint256 priceWei,
            uint256 stock,
            bool active
        )
    {
        Product memory p = products[productId];
        return (p.id, p.name, p.priceWei, p.stock, p.active);
    }

    function buyProduct(uint256 productId, uint256 quantity)
        external
        payable
        validProduct(productId)
    {
        require(quantity > 0, "Quantity must be greater than zero");

        Product storage p = products[productId];

        require(p.active, "Product is inactive");
        require(p.stock >= quantity, "Not enough stock");

        uint256 totalCost = p.priceWei * quantity;
        require(msg.value == totalCost, "Incorrect payment amount");

        p.stock -= quantity;
        ownedItems[msg.sender][productId] += quantity;

        emit ProductPurchased(
            msg.sender,
            productId,
            p.name,
            quantity,
            totalCost
        );
    }

    function restockProduct(uint256 productId, uint256 amount)
        external
        onlyOwner
        validProduct(productId)
    {
        require(amount > 0, "Restock amount must be greater than zero");

        Product storage p = products[productId];
        p.stock += amount;

        emit ProductRestocked(productId, p.name, amount, p.stock);
    }

    function updateProduct(
        uint256 productId,
        uint256 newPriceWei,
        bool active
    ) external onlyOwner validProduct(productId) {
        require(newPriceWei > 0, "Price must be greater than zero");

        Product storage p = products[productId];
        p.priceWei = newPriceWei;
        p.active = active;

        emit ProductUpdated(productId, p.name, newPriceWei, active);
    }

    function getOwnedQuantity(address buyer, uint256 productId)
        external
        view
        validProduct(productId)
        returns (uint256)
    {
        return ownedItems[buyer][productId];
    }

    function withdraw() external onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "No funds to withdraw");

        (bool success, ) = payable(owner).call{value: balance}("");
        require(success, "Withdraw failed");
    }
}