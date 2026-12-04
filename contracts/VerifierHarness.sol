// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {SlhDsaSha2128sVerifier} from "./SlhDsaSha2128sVerifier.sol";

/// @dev Exposes the library for tests and gas measurements.
contract VerifierHarness {
    function verify(bytes32 pk, bytes calldata ctx, bytes calldata message, bytes calldata sig)
        external
        view
        returns (bool)
    {
        return SlhDsaSha2128sVerifier.verify(pk, ctx, message, sig);
    }
}
