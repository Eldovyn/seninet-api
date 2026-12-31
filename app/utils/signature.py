import time

from eth_abi import encode as abi_encode
from eth_account import Account
from eth_account.messages import encode_defunct
from eth_utils import keccak
from web3 import Web3

ACTION_HASHES = {
    "MINT": keccak(text="MINT"),
    "UPDATE": keccak(text="UPDATE"),
    "BURN": keccak(text="BURN"),
}


def to_eth_signed_message_hash(message_hash: bytes) -> bytes:
    """Mirror OpenZeppelin MessageHashUtils.toEthSignedMessageHash(bytes32)."""
    prefix = b"\x19Ethereum Signed Message:\n" + str(len(message_hash)).encode()
    return keccak(prefix + message_hash)


def compute_message_hash(
    account: str,
    action_hash: bytes,
    data_hash: bytes,
    nonce: int,
    deadline: int,
    contract_address: str,
    chain_id: int,
) -> bytes:
    """Mirror SeniNet.getMessageHash()."""
    types = [
        "address",
        "bytes32",
        "bytes32",
        "uint256",
        "uint256",
        "address",
        "uint256",
    ]
    values = [
        account,
        action_hash,
        data_hash,
        nonce,
        deadline,
        contract_address,
        chain_id,
    ]
    return keccak(abi_encode(types, values))


def compute_data_hash(action: str, uri: str | None, token_id: int | None) -> bytes:
    if action == "MINT":
        return keccak(abi_encode(["string"], [uri]))
    if action == "UPDATE":
        return keccak(abi_encode(["uint256", "string"], [token_id, uri]))
    return keccak(abi_encode(["uint256"], [token_id]))


def build_mint_signature(
    action: str,
    recipient: str,
    uri: str | None,
    token_id: int | None,
    deadline: int | None,
    nonce: int | None,
    contract_address: str,
    chain_id: int,
    private_key: str,
    mint_signer: str,
) -> dict:
    """Build signature payload yang identik dengan seninet-smart-contract/scripts/sign_mint.py."""
    action = action.upper()
    if action not in ACTION_HASHES:
        raise ValueError(f"Action tidak valid: {action}")

    if not Web3.is_address(recipient):
        raise ValueError(f"Recipient tidak valid: {recipient}")
    recipient = Web3.to_checksum_address(recipient)

    if not Web3.is_address(contract_address):
        raise ValueError(f"Contract address tidak valid: {contract_address}")
    contract_address = Web3.to_checksum_address(contract_address)

    if not Web3.is_address(mint_signer):
        raise ValueError("PUBLIC_KEY_SIGNER (mintSigner) tidak valid")
    mint_signer = Web3.to_checksum_address(mint_signer)

    if action == "MINT" and not uri:
        raise ValueError("uri wajib untuk action MINT")
    if action == "UPDATE" and (not uri or token_id is None):
        raise ValueError("uri dan token_id wajib untuk action UPDATE")
    if action == "BURN" and token_id is None:
        raise ValueError("token_id wajib untuk action BURN")

    if deadline is None:
        deadline = int(time.time()) + 300

    # Nonce default 0 (tanpa interaksi database/kontrak), override lewat request.
    if nonce is None:
        nonce = 0

    action_hash = ACTION_HASHES[action]
    data_hash = compute_data_hash(action, uri, token_id)

    message_hash = compute_message_hash(
        recipient,
        action_hash,
        data_hash,
        nonce,
        deadline,
        contract_address,
        chain_id,
    )
    eth_signed_hash = to_eth_signed_message_hash(message_hash)

    account = Account.from_key(private_key)
    signed = account.sign_message(encode_defunct(primitive=message_hash))
    signature = signed.signature

    recovered = Account.recover_message(
        encode_defunct(primitive=message_hash), signature=signature
    )
    if recovered.lower() != mint_signer.lower():
        raise ValueError(
            f"Signature tidak cocok dengan mintSigner: recovered={recovered}, expected={mint_signer}"
        )

    return {
        "action": action,
        "contract": contract_address,
        "recipient": recipient,
        "chain_id": chain_id,
        "nonce": nonce,
        "deadline": deadline,
        "uri": uri,
        "token_id": token_id,
        "action_hash": "0x" + action_hash.hex(),
        "data_hash": "0x" + data_hash.hex(),
        "message_hash": "0x" + message_hash.hex(),
        "eth_signed_hash": "0x" + eth_signed_hash.hex(),
        "signature": "0x" + signature.hex(),
        "recovered": recovered,
    }
