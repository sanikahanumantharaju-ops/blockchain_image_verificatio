// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract ImageVerification {

    mapping(string => bool) public imageHashes;

    function storeHash(string memory hash) public {
        imageHashes[hash] = true;
    }

    function verifyHash(string memory hash) public view returns (bool) {
        return imageHashes[hash];
    }
}