import socket
import re

def encode_oid(oid_str):
    parts = [int(x) for x in oid_str.strip('.').split('.')]
    if len(parts) < 2: return b''
    encoded = [40 * parts[0] + parts[1]]
    for part in parts[2:]:
        if part == 0:
            encoded.append(0)
            continue
        chunks = []
        while part > 0:
            chunks.append(part & 0x7f)
            part >>= 7
        chunks.reverse()
        for i in range(len(chunks) - 1):
            chunks[i] |= 0x80
        encoded.extend(chunks)
    res = bytes(encoded)
    return bytes([0x06, len(res)]) + res

def build_snmp_get_packet(community, oid_str):
    version = b'\x02\x01\x01'
    comm_bytes = community.encode('ascii')
    comm_encoded = b'\x04' + bytes([len(comm_bytes)]) + comm_bytes
    req_id_err = b'\x02\x04\x00\x12\xd6\x87\x02\x01\x00\x02\x01\x00'
    enc_oid = encode_oid(oid_str)
    null_val = b'\x05\x00'
    varbind = b'\x30' + bytes([len(enc_oid) + len(null_val)]) + enc_oid + null_val
    varbind_list = b'\x30' + bytes([len(varbind)]) + varbind
    pdu_content = req_id_err + varbind_list
    pdu = b'\xa0' + bytes([len(pdu_content)]) + pdu_content 
    packet_content = version + comm_encoded + pdu
    packet = b'\x30' + bytes([len(packet_content)]) + packet_content
    return packet

def build_snmp_getnext_packet(community, oid_str):
    version = b'\x02\x01\x01'
    comm_bytes = community.encode('ascii')
    comm_encoded = b'\x04' + bytes([len(comm_bytes)]) + comm_bytes
    req_id_err = b'\x02\x04\x00\x12\xd6\x87\x02\x01\x00\x02\x01\x00'
    enc_oid = encode_oid(oid_str)
    null_val = b'\x05\x00'
    varbind = b'\x30' + bytes([len(enc_oid) + len(null_val)]) + enc_oid + null_val
    varbind_list = b'\x30' + bytes([len(varbind)]) + varbind
    pdu_content = req_id_err + varbind_list
    pdu = b'\xa1' + bytes([len(pdu_content)]) + pdu_content 
    packet_content = version + comm_encoded + pdu
    packet = b'\x30' + bytes([len(packet_content)]) + packet_content
    return packet

def parse_snmp_response(data):
    try:
        text_chars = [chr(b) if 32 <= b <= 126 else ' ' for b in data]
        readable_text = "".join(text_chars)
        if "public" in readable_text:
            payload = readable_text.split("public")[-1]
            match = re.search(r'[A-Za-z].*', payload)
            return match.group(0).strip() if match else payload.strip()
        return readable_text.strip()
    except:
        return "Ошибка разбора"

def snmp_get_raw(ip, port, community, oid):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)
    packet = build_snmp_get_packet(community, oid)
    try:
        sock.sendto(packet, (ip, port))
        data, _ = sock.recvfrom(2048)
        result = parse_snmp_response(data)
        return [{"oid": oid, "value": result}]
    finally:
        sock.close()

def snmp_walk_raw(ip, port, community, base_oid):
    results = []
    current_oid = base_oid
    
    for i in range(10): 
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(2.0)
        packet = build_snmp_getnext_packet(community, current_oid)
        try:
            sock.sendto(packet, (ip, port))
            data, _ = sock.recvfrom(2048)
            
            val = parse_snmp_response(data)
            
            
            if not val or val == "Ошибка разбора" or "Raw" in val:
                break
                
            results.append({"oid": current_oid, "value": val})
        
            parts = current_oid.split('.')
            last_part = int(parts[-1])
            parts[-1] = str(last_part + 1)
            current_oid = ".".join(parts)
            
        except Exception:
            break
        finally:
            sock.close()
            
    return results