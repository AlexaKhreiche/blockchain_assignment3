// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract TicketMarketplace {
    address public owner;
    uint256 public nextEventId;
    uint256 public nextTicketId;

    struct EventInfo {
        uint256 id;
        string name;
        string date;
        uint256 primaryPriceWei;
        uint256 availableTickets;
        bool active;
    }

    struct Ticket {
        uint256 id;
        uint256 eventId;
        address owner;
        bool exists;
        bool listedForResale;
        uint256 resalePriceWei;
    }

    mapping(uint256 => EventInfo) private eventsById;
    mapping(uint256 => Ticket) private ticketsById;

    event EventCreated(
        uint256 indexed eventId,
        string name,
        string date,
        uint256 primaryPriceWei,
        uint256 availableTickets
    );

    event TicketPurchased(
        uint256 indexed ticketId,
        uint256 indexed eventId,
        address indexed buyer,
        uint256 pricePaid
    );

    event TicketTransferred(
        uint256 indexed ticketId,
        address indexed from,
        address indexed to
    );

    event TicketListedForResale(
        uint256 indexed ticketId,
        address indexed seller,
        uint256 resalePriceWei
    );

    event TicketResaleCancelled(
        uint256 indexed ticketId,
        address indexed seller
    );

    event TicketResold(
        uint256 indexed ticketId,
        address indexed oldOwner,
        address indexed newOwner,
        uint256 pricePaid
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "Only admin can perform this action");
        _;
    }

    modifier validEvent(uint256 eventId) {
        require(eventId < nextEventId, "Invalid event id");
        _;
    }

    modifier validTicket(uint256 ticketId) {
        require(ticketsById[ticketId].exists, "Invalid ticket id");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /// @notice Admin creates a new event with ticket supply and price.
    function createEvent(
        string memory name,
        string memory date,
        uint256 primaryPriceWei,
        uint256 availableTickets
    ) external onlyOwner {
        require(bytes(name).length > 0, "Event name required");
        require(bytes(date).length > 0, "Event date required");
        require(primaryPriceWei > 0, "Price must be greater than zero");
        require(availableTickets > 0, "Ticket supply must be greater than zero");

        uint256 eventId = nextEventId;

        eventsById[eventId] = EventInfo({
            id: eventId,
            name: name,
            date: date,
            primaryPriceWei: primaryPriceWei,
            availableTickets: availableTickets,
            active: true
        });

        nextEventId++;

        emit EventCreated(eventId, name, date, primaryPriceWei, availableTickets);
    }

    /// @notice Admin updates the primary price or active state of an event.
    function updateEvent(
        uint256 eventId,
        uint256 newPrimaryPriceWei,
        bool active
    ) external onlyOwner validEvent(eventId) {
        require(newPrimaryPriceWei > 0, "Price must be greater than zero");
        EventInfo storage e = eventsById[eventId];
        e.primaryPriceWei = newPrimaryPriceWei;
        e.active = active;
    }

    /// @notice Returns a single event by id.
    function getEvent(uint256 eventId)
        external
        view
        validEvent(eventId)
        returns (
            uint256 id,
            string memory name,
            string memory date,
            uint256 primaryPriceWei,
            uint256 availableTickets,
            bool active
        )
    {
        EventInfo memory e = eventsById[eventId];
        return (e.id, e.name, e.date, e.primaryPriceWei, e.availableTickets, e.active);
    }

    /// @notice Returns the total number of events created.
    function getEventCount() external view returns (uint256) {
        return nextEventId;
    }

    /// @notice Buy a new primary-market ticket for an event.
    function buyPrimaryTicket(uint256 eventId) external payable validEvent(eventId) {
        EventInfo storage e = eventsById[eventId];
        require(e.active, "Event is inactive");
        require(e.availableTickets > 0, "No tickets available");
        require(msg.value == e.primaryPriceWei, "Incorrect payment amount");

        uint256 ticketId = nextTicketId;
        ticketsById[ticketId] = Ticket({
            id: ticketId,
            eventId: eventId,
            owner: msg.sender,
            exists: true,
            listedForResale: false,
            resalePriceWei: 0
        });

        nextTicketId++;
        e.availableTickets--;

        emit TicketPurchased(ticketId, eventId, msg.sender, msg.value);
    }

    /// @notice Transfer a ticket to another address.
    function transferTicket(uint256 ticketId, address to)
        external
        validTicket(ticketId)
    {
        require(to != address(0), "Invalid recipient");
        Ticket storage t = ticketsById[ticketId];
        require(t.owner == msg.sender, "Only ticket owner can transfer");
        require(!t.listedForResale, "Cancel resale before transfer");

        address previousOwner = t.owner;
        t.owner = to;

        emit TicketTransferred(ticketId, previousOwner, to);
    }

    /// @notice Owner lists a ticket for resale.
    function listTicketForResale(uint256 ticketId, uint256 resalePriceWei)
        external
        validTicket(ticketId)
    {
        Ticket storage t = ticketsById[ticketId];
        require(t.owner == msg.sender, "Only ticket owner can list");
        require(!t.listedForResale, "Ticket already listed");
        require(resalePriceWei > 0, "Resale price must be greater than zero");

        t.listedForResale = true;
        t.resalePriceWei = resalePriceWei;

        emit TicketListedForResale(ticketId, msg.sender, resalePriceWei);
    }

    /// @notice Owner cancels a resale listing.
    function cancelResale(uint256 ticketId)
        external
        validTicket(ticketId)
    {
        Ticket storage t = ticketsById[ticketId];
        require(t.owner == msg.sender, "Only ticket owner can cancel resale");
        require(t.listedForResale, "Ticket is not listed");

        t.listedForResale = false;
        t.resalePriceWei = 0;

        emit TicketResaleCancelled(ticketId, msg.sender);
    }

    /// @notice Buy a listed resale ticket from its current owner.
    function buyResaleTicket(uint256 ticketId)
        external
        payable
        validTicket(ticketId)
    {
        Ticket storage t = ticketsById[ticketId];
        require(t.listedForResale, "Ticket is not listed for resale");
        require(t.owner != msg.sender, "Owner cannot buy own ticket");
        require(msg.value == t.resalePriceWei, "Incorrect payment amount");

        address seller = t.owner;
        uint256 resalePrice = t.resalePriceWei;

        t.owner = msg.sender;
        t.listedForResale = false;
        t.resalePriceWei = 0;

        (bool success, ) = payable(seller).call{value: resalePrice}("");
        require(success, "Payment to seller failed");

        emit TicketResold(ticketId, seller, msg.sender, resalePrice);
    }

    /// @notice Returns ticket details for a specific ticket id.
    function getTicket(uint256 ticketId)
        external
        view
        validTicket(ticketId)
        returns (
            uint256 id,
            uint256 eventId,
            address ticketOwner,
            bool listedForResale,
            uint256 resalePriceWei
        )
    {
        Ticket memory t = ticketsById[ticketId];
        return (t.id, t.eventId, t.owner, t.listedForResale, t.resalePriceWei);
    }

    /// @notice Admin withdraws primary market sales from the contract.
    function withdrawPrimarySales() external onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "No funds to withdraw");

        (bool success, ) = payable(owner).call{value: balance}("");
        require(success, "Withdraw failed");
    }
}