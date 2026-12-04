// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title SLH-DSA-SHA2-128s signature verification (FIPS 205)
/// @notice Verifies standard, stateless hash-based signatures using the SHA-256 precompile.
/// @dev Research code. Not audited. Function and variable names follow FIPS 205.
///      Parameters: n=16, h=63, d=7, h'=9, a=12, k=14, lg_w=4, m=30.
library SlhDsaSha2128sVerifier {
    uint256 internal constant SIG_BYTES = 7856;

    /// @param pk      PK.seed (16 bytes) followed by PK.root (16 bytes)
    /// @param ctx     context string, at most 255 bytes
    /// @param message message to verify
    /// @param sig     7,856-byte signature
    function verify(bytes32 pk, bytes memory ctx, bytes memory message, bytes calldata sig)
        internal
        view
        returns (bool)
    {
        if (sig.length != SIG_BYTES || ctx.length > 255) return false;
        // M' = 0x00 || len(ctx) || ctx || M   (pure SLH-DSA, FIPS 205 Algorithm 24)
        return verifyInternal(pk, abi.encodePacked(bytes1(0), uint8(ctx.length), ctx, message), sig);
    }

    /// @dev slh_verify_internal (FIPS 205 Algorithm 20) on an already formatted message.
    function verifyInternal(bytes32 pk, bytes memory m, bytes calldata sig) internal view returns (bool ok) {
        if (sig.length != SIG_BYTES) return false;

        // H_msg = MGF1-SHA-256(R || PK.seed || SHA-256(R || PK.seed || PK.root || M), 30)
        bytes16 r = bytes16(sig[0:16]);
        bytes16 pkSeed = bytes16(pk);
        bytes32 inner = sha256(abi.encodePacked(r, pk, m));
        uint256 digest = uint256(sha256(abi.encodePacked(r, pkSeed, inner, uint32(0))));

        assembly ("memory-safe") {
            let HI := 0xffffffffffffffffffffffffffffffff00000000000000000000000000000000

            // Tweakable hash F / H / T_l: Trunc_16(SHA-256(PK.seed || 0^48 || ADRSc || data)).
            // `buf` holds PK.seed and the zero padding in its first 64 bytes, the 22-byte
            // compressed address at offset 64 and `len` bytes of data at offset 86.
            function th(buf, adrs, len) -> out {
                mstore(add(buf, 54), adrs) // low 22 bytes land at offset 64; high bytes are zero padding
                if iszero(staticcall(gas(), 2, buf, add(86, len), 0, 32)) { revert(0, 0) }
                out := and(mload(0), 0xffffffffffffffffffffffffffffffff00000000000000000000000000000000)
            }

            // Two scratch buffers: bufF for single hashes, bufT to accumulate inputs of T_l.
            let bufF := mload(0x40)
            let bufT := add(bufF, 704)
            mstore(0x40, add(bufT, 704))
            mstore(bufF, and(pk, HI))
            mstore(add(bufF, 32), 0)
            mstore(bufT, and(pk, HI))
            mstore(add(bufT, 32), 0)

            // Compressed address layout (22 bytes, as a 176-bit integer):
            // layer << 168 | tree << 104 | type << 96 | word1 << 64 | word2 << 32 | word3
            let idxTree := and(shr(32, digest), 0x3fffffffffffff) // 54 bits
            let idxLeaf := and(shr(16, digest), 0x1ff) // 9 bits
            let off := add(sig.offset, 16)
            let node

            // --- FORS: recompute the k = 14 tree roots, then compress them (Algorithm 17)
            {
                let base := or(shl(104, idxTree), or(shl(96, 3), shl(64, idxLeaf))) // FORS_TREE
                for { let i := 0 } lt(i, 14) { i := add(i, 1) } {
                    let index := and(shr(sub(244, mul(12, i)), digest), 0xfff)
                    let treeIndex := add(shl(12, i), index)
                    mstore(add(bufF, 86), calldataload(off))
                    off := add(off, 16)
                    node := th(bufF, or(base, treeIndex), 16)
                    for { let j := 0 } lt(j, 12) { j := add(j, 1) } {
                        let sibling := and(calldataload(off), HI)
                        off := add(off, 16)
                        treeIndex := shr(1, treeIndex)
                        switch and(shr(j, index), 1)
                        case 0 {
                            mstore(add(bufF, 86), node)
                            mstore(add(bufF, 102), sibling)
                        }
                        default {
                            mstore(add(bufF, 86), sibling)
                            mstore(add(bufF, 102), node)
                        }
                        node := th(bufF, or(base, or(shl(32, add(j, 1)), treeIndex)), 32)
                    }
                    mstore(add(add(bufT, 86), shl(4, i)), node)
                }
                node := th(bufT, or(shl(104, idxTree), or(shl(96, 4), shl(64, idxLeaf))), 224) // FORS_ROOTS
            }

            // --- Hypertree: d = 7 XMSS layers, each a WOTS+ signature and an authentication path
            for { let layer := 0 } lt(layer, 7) { layer := add(layer, 1) } {
                let base := or(shl(168, layer), shl(104, idxTree))
                let wotsBase := or(base, shl(64, idxLeaf)) // WOTS_HASH (type 0)
                let csum := 0
                for { let i := 0 } lt(i, 35) { i := add(i, 1) } {
                    let digit
                    switch lt(i, 32)
                    case 1 {
                        digit := and(shr(sub(252, shl(2, i)), node), 0xf)
                        csum := add(csum, sub(15, digit))
                    }
                    default { digit := and(shr(shl(2, sub(34, i)), csum), 0xf) }
                    let x := and(calldataload(off), HI)
                    off := add(off, 16)
                    let chainAdrs := or(wotsBase, shl(32, i))
                    for { let j := digit } lt(j, 15) { j := add(j, 1) } {
                        mstore(add(bufF, 86), x)
                        x := th(bufF, or(chainAdrs, j), 16)
                    }
                    mstore(add(add(bufT, 86), shl(4, i)), x)
                }
                node := th(bufT, or(base, or(shl(96, 1), shl(64, idxLeaf))), 560) // WOTS_PK

                let treeBase := or(base, shl(96, 2)) // TREE
                for { let k := 0 } lt(k, 9) { k := add(k, 1) } {
                    let sibling := and(calldataload(off), HI)
                    off := add(off, 16)
                    switch and(shr(k, idxLeaf), 1)
                    case 0 {
                        mstore(add(bufF, 86), node)
                        mstore(add(bufF, 102), sibling)
                    }
                    default {
                        mstore(add(bufF, 86), sibling)
                        mstore(add(bufF, 102), node)
                    }
                    node := th(bufF, or(treeBase, or(shl(32, add(k, 1)), shr(add(k, 1), idxLeaf))), 32)
                }
                idxLeaf := and(idxTree, 0x1ff)
                idxTree := shr(9, idxTree)
            }

            ok := eq(node, shl(128, pk))
        }
    }
}
