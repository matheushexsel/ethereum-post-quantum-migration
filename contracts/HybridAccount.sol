// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {SlhDsaSha2128sVerifier} from "./SlhDsaSha2128sVerifier.sol";

/// @title Hybrid ECDSA + SLH-DSA smart account
/// @notice Every action needs a secp256k1 signature AND a FIPS 205 SLH-DSA-SHA2-128s signature
///         over the same digest. Breaking either scheme alone does not move the funds.
/// @dev Research code. Not audited. Not wired to ERC-4337; see docs/hybrid-account.md.
contract HybridAccount {
    /// Context string that separates these signatures from any other use of the same key.
    bytes public constant PQ_CONTEXT = "eth-pq-hybrid-account-v0";
    bytes4 internal constant ERC1271_MAGIC = 0x1626ba7e;
    uint256 internal constant SECP256K1_HALF_N =
        0x7FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF5D576E7357A4501DDFE92F46681B20A0;

    address public ecdsaSigner;
    bytes32 public pqPublicKey; // PK.seed || PK.root
    uint256 public nonce;

    event Executed(uint256 indexed nonce, address indexed to, uint256 value);
    event KeysChanged(address ecdsaSigner, bytes32 pqPublicKey);

    error InvalidEcdsaSignature();
    error InvalidPostQuantumSignature();
    error CallFailed(bytes returnData);
    error OnlySelf();
    error ZeroKey();

    constructor(address ecdsaSigner_, bytes32 pqPublicKey_) payable {
        _setKeys(ecdsaSigner_, pqPublicKey_);
    }

    receive() external payable {}

    /// @notice Digest both keys must sign to authorise a call.
    function executionDigest(uint256 nonce_, address to, uint256 value, bytes calldata data)
        public
        view
        returns (bytes32)
    {
        return keccak256(abi.encode("execute", block.chainid, address(this), nonce_, to, value, keccak256(data)));
    }

    /// @notice Digest both keys must sign for an ERC-1271 check of `hash`.
    function messageDigest(bytes32 hash) public view returns (bytes32) {
        return keccak256(abi.encode("erc1271", block.chainid, address(this), hash));
    }

    /// @notice Executes a call. Anyone may submit it; only the two signatures authorise it.
    function execute(
        address to,
        uint256 value,
        bytes calldata data,
        bytes calldata ecdsaSig,
        bytes calldata pqSig
    ) external returns (bytes memory) {
        uint256 current = nonce;
        bytes32 digest = executionDigest(current, to, value, data);
        if (!_checkEcdsa(digest, ecdsaSig)) revert InvalidEcdsaSignature();
        if (!_checkPostQuantum(digest, pqSig)) revert InvalidPostQuantumSignature();
        nonce = current + 1;
        (bool success, bytes memory returnData) = to.call{value: value}(data);
        if (!success) revert CallFailed(returnData);
        emit Executed(current, to, value);
        return returnData;
    }

    /// @notice Replaces both keys. Callable only through `execute`, so it needs both current keys.
    function setKeys(address ecdsaSigner_, bytes32 pqPublicKey_) external {
        if (msg.sender != address(this)) revert OnlySelf();
        _setKeys(ecdsaSigner_, pqPublicKey_);
    }

    /// @notice ERC-1271. `signature` is the 65-byte ECDSA signature followed by the SLH-DSA signature, both over messageDigest(hash).
    function isValidSignature(bytes32 hash, bytes calldata signature) external view returns (bytes4) {
        if (signature.length < 65) return 0xffffffff;
        bytes32 digest = messageDigest(hash);
        if (_checkEcdsa(digest, signature[0:65]) && _checkPostQuantum(digest, signature[65:])) return ERC1271_MAGIC;
        return 0xffffffff;
    }

    function _setKeys(address ecdsaSigner_, bytes32 pqPublicKey_) private {
        if (ecdsaSigner_ == address(0) || pqPublicKey_ == bytes32(0)) revert ZeroKey();
        ecdsaSigner = ecdsaSigner_;
        pqPublicKey = pqPublicKey_;
        emit KeysChanged(ecdsaSigner_, pqPublicKey_);
    }

    function _checkEcdsa(bytes32 digest, bytes calldata sig) private view returns (bool) {
        if (sig.length != 65) return false;
        bytes32 r = bytes32(sig[0:32]);
        bytes32 s = bytes32(sig[32:64]);
        uint8 v = uint8(sig[64]);
        if (uint256(s) > SECP256K1_HALF_N || (v != 27 && v != 28)) return false;
        address recovered = ecrecover(digest, v, r, s);
        return recovered != address(0) && recovered == ecdsaSigner;
    }

    function _checkPostQuantum(bytes32 digest, bytes calldata sig) private view returns (bool) {
        return SlhDsaSha2128sVerifier.verify(pqPublicKey, PQ_CONTEXT, abi.encodePacked(digest), sig);
    }
}
