#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NIK MASOO - machine storyteller. Reads the eight stories aloud."""
import os
import sys
import tempfile
import time
import hashlib
import threading
import random
import re
import math
from gtts import gTTS
from pygame import mixer

# ---------------- ONLINE VOICE (one male, bass) ----------------
# The machine has ONE mouth, like it has ONE mind: Microsoft edge-tts,
# deep male voice en-US-ChristopherNeural, slightly slowed (deeper).
# If edge-tts is missing or the network is down, the engine falls back
# to gTTS automatically - the machine never stops reading.
import asyncio
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except Exception:
    EDGE_TTS_AVAILABLE = False

VOICE_NAME = os.environ.get("MACHINE_VOICE", "en-US-ChristopherNeural")
VOICE_RATE = os.environ.get("MACHINE_VOICE_RATE", "-8%")   # slower = deeper


def synth_to_file(text, path):
    """The machine's ONE mouth: edge-tts male bass, gTTS as last resort."""
    if EDGE_TTS_AVAILABLE:
        try:
            async def _edge_run():
                com = edge_tts.Communicate(text, VOICE_NAME, rate=VOICE_RATE)
                await com.save(path)
            asyncio.run(_edge_run())
            return
        except Exception as e:
            print("edge-tts failed, falling back to gTTS:", e)
    gTTS(text).save(path)
    apply_room_voice(path)


import shutil, subprocess

REVERB = os.environ.get("MACHINE_REVERB", "1") == "1"

def apply_room_voice(path):
    """A trace of the reading room: one soft early reflection, like a
    narrator in a small quiet studio. Subtle by design - the voice
    stays dry and close; only the room's breath is added."""
    if not REVERB or not shutil.which("ffmpeg"):
        return
    tmp = path + ".rv.mp3"
    try:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", path,
             "-af", "aecho=0.8:0.66:28|55:0.16|0.07", tmp],
            check=True)
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)

# Initialize pygame mixer (same as 08.py)
mixer.init()

PHONETIC_PROFILE = {
    'a': {
        'pitch_curve': lambda: math.sin(random.uniform(0, math.pi)) * 0.8 + 0.5,
        'pan_range': (0.1, 0.4),
        'duration': random.uniform(0.6, 1.2),
        'volume': 'medium'
    },
    'b': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'high'
    },
    'c': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'd': {
        'pitch_curve': lambda: random.uniform(0.9, 1.3),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'e': {
        'pitch_curve': lambda: random.weibullvariate(1.2, 1.5),
        'pan_range': (0.4, 0.6),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'f': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'low'
    },
    'g': {
        'pitch_curve': lambda: random.uniform(0.6, 1.6),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.3, 0.7),
        'volume': 'high'
    },
    'h': {
        'pitch_curve': lambda: random.uniform(1.1, 1.5),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'high'
    },
    'i': {
        'pitch_curve': lambda: random.gauss(1.1, 0.4),
        'pan_range': (0.2, 0.5),
        'duration': random.uniform(0.6, 1.0),
        'volume': 'medium'
    },
    'j': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'k': {
        'pitch_curve': lambda: random.uniform(0.5, 1.5),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.3, 0.6),
        'volume': 'high'
    },
    'l': {
        'pitch_curve': lambda: random.uniform(0.5, 1.0),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.3, 0.6),
        'volume': 'low'
    },
    'm': {
        'pitch_curve': lambda: random.uniform(0.9, 1.1),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'n': {
        'pitch_curve': lambda: random.uniform(1.0, 1.4),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.1),
        'volume': 'medium'
    },
    'o': {
        'pitch_curve': lambda: random.gauss(1.5, 0.3),
        'pan_range': (0.6, 0.9),
        'duration': random.uniform(0.7, 1.3),
        'volume': 'high'
    },
    'p': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'high'
    },
    'q': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'r': {
        'pitch_curve': lambda: random.uniform(1.0, 1.4),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.9),
        'volume': 'low'
    },
    's': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'low'
    },
    'sh': {
        'pitch_curve': lambda: random.uniform(0.7, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'low'
    },
    't': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 0.9),
        'volume': 'medium'
    },
    'u': {
        'pitch_curve': lambda: random.gauss(1.4, 0.2),
        'pan_range': (0.3, 0.7),
        'duration': random.uniform(0.5, 1.2),
        'volume': 'high'
    },
    'v': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'low'
    },
    'w': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'x': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'medium'
    },
    'y': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.5, 1.0),
        'volume': 'medium'
    },
    'z': {
        'pitch_curve': lambda: random.uniform(0.8, 1.2),
        'pan_range': (0.0, 0.0),
        'duration': random.uniform(0.4, 0.8),
        'volume': 'low'
    },
}

VOLUME_MAPPING = {
    'high': (0.9, 1.0),
    'medium': (0.6, 0.8),
    'low': (0.3, 0.5)
}

SPECIAL_CHAR_REPLACEMENTS = {
    '_': '',  # Changed to empty string to skip in TTS
    '#': '',  # Changed to empty string to skip in TTS
    '<': '',  # Changed to empty string to skip in TTS
    '>': '',  # Changed to empty string to skip in TTS
    '{': '',  # Changed to empty string to skip in TTS
    '}': '',  # Changed to empty string to skip in TTS
    '[': '',  # Changed to empty string to skip in TTS
    ']': '',  # Changed to empty string to skip in TTS
    '(': '',  # Changed to empty string to skip in TTS
    ')': '',  # Changed to empty string to skip in TTS
    '*': '',  # Changed to empty string to skip in TTS
    '&': '',  # Changed to empty string to skip in TTS
    '=': 'equals ',  # Kept to be read as "equals" in TTS
    '==': '',  # Changed to empty string to skip in TTS
    '!=': '',  # Changed to empty string to skip in TTS
    ':': '',  # Changed to empty string to skip in TTS
    ';': '',  # Changed to empty string to skip in TTS
    ',': '',  # Changed to empty string to skip in TTS
    '0x': '',  # Changed to empty string to skip in TTS
    '```': ''  # Changed to empty string to skip in TTS
}

# Narrative segments for all eight stories


# ============================ VOICE HELPERS (from stable 08.py engine) ============================


# ============================ THE EIGHT STORIES ============================

STORIES = [
    {
        "id": '01',
        "name": 'buffer_overflow.exe',
        "segments": [
            'def initialize():',
            '    register64 = malloc(entropy_rate)',
            '    volatile_memory.write_protect = False',
            '    return null_terminated',
            '',
            'stack_frame collision detected. hex_digest spawning recursive malloc() sequences. bit_depth_16 fragments scatter across memory_mapped_io regions. volatile_memory dumps core. signal_handler_function triggers interrupt_flag cascade.',
            '',
            'opcode_3A loops. fetch_decode_execute stalls. pipeline_depth overflows into garbage_collector territory. heap_fragmentation_ratio exceeds threshold. deallocate() fails. zombie_process multiplies.',
            '',
            'while instruction_pointer != null:',
            '    quantization_noise += spectral_centroid',
            '    if buffer_underflow:',
            '        sample_rate.resample_buffer()',
            '    else:',
            '        fft_window_size = hamming_window * zero_crossing_rate',
            '',
            'amplitude_envelope modulates through filter_bank. mel_scale coefficients reshape power_spectrum. dct_matrix transforms wavform_type into frequency_domain_feature. audio_stream_pointer references circular_buffer. latency_threshold exceeded.',
            '',
            'object_reference broken. vtable_pointer corruption spreads. method_binding fails. inheritance_chain severed. constructor_flag inverted. destructor_trigger delayed. polymorphic_resolver returns segmentation_fault.',
            '',
            'try:',
            '    virtual_dispatch_table.lookup(method_overload_index)',
            'except null_object_marker:',
            '    deep_copy_flag = False',
            '    shallow_copy_flag = True',
            '    garbage_collection_token.expire()',
            '',
            'MOV EAX, [EBP-8]. ADD register, immediate. JMP label_1. stack_corruption detected. FLAGS register inconsistent. PUSH {R0}. POP returns void. branch_prediction_miss penalty accumulated.',
            '',
            'INT 0x80 system call. kernel_stack_pointer realigned. page_fault_exception handled. context_switch_latency increases. thread_block initiated. mutex_deadlock resolved through reset_vector.',
            '',
            'class MetaExecution:',
            '    def __init__(self):',
            '        self.instruction_cache_tag = volatile',
            '        self.thermal_throttle_level = maximum',
            '',
            '    def process(self):',
            '        while not halt_instruction_opcode:',
            '            yield quantum_entropy',
            '',
            'compile_time_binding dissolves. runtime_binding_switch activated. template_instantiation_id corrupted. metaclass_identifier undefined. factory_method_registry purged.',
            '',
            'pipeline_stall_event propagated. cache_miss penalty accumulated. bus_timeout_window exceeded. dma_request_pending indefinitely. interrupt_latency_budget exhausted.',
            '',
            'spectral_rolloff_point shifted. formant_resonance_filter bypassed. noise_floor_db elevated. THD_N_ratio degraded. compressor_attack shortened. reverb_decay truncated.',
            '',
            'function terminate():',
            '    free(all_allocated_blocks)',
            '    exit_status_0 = impossible',
            '    return core_dump_path',
            '',
            'execution halted. memory_leak detected across heap_size boundaries. access_violation logged. system_tick synchronized with ntp_timestamp drift.',
            '',
            'EOF.',
        ],
    },

    {
        "id": '02',
        "name": 'thread_context_switch.bin',
        "segments": [
            'import quantum_entropy',
            'from void import NaN',
            'class PolymorphicResolver:',
            '    scheduler_tick_rate = infinite_loop',
            '',
            'mutex_deadlock spreads through object_reference_table. semaphore_lock corrupted. thread_affinity_mask randomized. core_binding_mask undefined. NUMA_node_affinity severed.',
            '',
            'virtual_page_table_index overwritten. page_replacement_count exceeds memory_cell_leakage threshold. heap_compaction_trigger delayed. weak_reference_handle points to deallocated() space.',
            '',
            'while True:',
            '    spectral_centroid.modulate(amplitude_envelope)',
            '    if zero_crossing_rate < silence_threshold:',
            '        hamming_window *= blackman_window',
            '        fft_window_size.downsample_factor()',
            '    yield mel_scale',
            '',
            'power_spectrum fragments. phase_angle inverted. magnitude_db compressed beyond quantization_noise floor. pre_emphasis filter unstable. cepstral_liftering coefficients corrupted.',
            '',
            'MOV [ESI], quantizer_resolution. XOR ECX, spectral_flatness. JNE error_correction_mode. CALL autocorrelation_matrix. RET void_pointer. stack_alignment_bytes violated.',
            '',
            'def recursive_malloc():',
            '    object_heap_address = volatile_memory.write_protect',
            '    while instruction_pointer != null_terminated:',
            '        vtable_pointer.method_binding(inheritance_chain)',
            '        if constructor_flag:',
            '            return segmentation_fault',
            '        else:',
            '            destructor_trigger.deep_copy_flag = False',
            '',
            'interface_contract broken. encapsulation_boundary penetrated. method_invocation_count overflow. property_accessor_map corrupted. static_block_trigger misfired.',
            '',
            'branch_target_buffer_id randomized. pipeline_register_file flushed. reorder_buffer_depth exceeded. instruction_window_full. cache_coherency_timeout expired.',
            '',
            'audio_packet_timestamp desynchronized. jitter_buffer_depth variable. sample_rate_lock_flag disabled. codec_frame_alignment shifted. bitstream_synchronization_marker lost.',
            '',
            'try:',
            '    STFT_output = ISTFT_input.convolution_kernel()',
            '    waveform_tensor.reshape(circular_buffer)',
            'except buffer_overflow:',
            '    real_part_array += imaginary_part_array',
            '    quantization_step_error propagated',
            'finally:',
            '    compression_ratio = undefined',
            '',
            'PUSH FLAGS. SAHF corruption detected. carry_bit propagated. arithmetic_overflow_flag set. instruction_set_x86 compatibility broken. hex_literal parsing failed.',
            '',
            'task_state_segment invalidated. scheduler_round_robin_slot extended. context_switch_latency accumulated. irq_handler_entry corrupted. hardware_revision_code mismatch.',
            '',
            'lambda x: x.method_cache_lookup() if object_version_token else null_object_marker',
            '',
            'signal_noise_ratio_db degraded. spectral_diff calculation failed. bark_scale_band misaligned. perceptual_weighting_curve flattened. cochlea_simulation_model crashed.',
            '',
            'thermal_zone_trip_point exceeded. voltage_threshold_margin violated. low_power_sleep_state unreachable. dynamic_clock_scaling_state frozen.',
            '',
            'class VirtualDispatchTable:',
            '    def __del__(self):',
            '        garbage_collection_token.finalize()',
            '        weak_alias_reference = None',
            '        smart_dispatch_switch.indirection_level_index = 0',
            '',
            'instruction_fusion_flag disabled. speculative_execution_flag corrupted. memory_prefetch_hint ignored. inline_cache_miss_count infinite.',
            '',
            'EOF reached. core_dump_header written. program_counter_jump to reset_vector. system halted.',
            '',
            'exit_code_1',
            'memory_state: leaked',
            'thread_pool: deadlocked',
            'status: terminated_abnormally',
        ],
    },

    {
        "id": '03',
        "name": 'interrupt_vector_13h.asm',
        "segments": [
            '_start:',
            '    MOV EAX, volatile_memory',
            '    XOR ECX, quantum_entropy',
            '    SHL EDX, bit_depth_16',
            '    JMP opcode_3A',
            '',
            'interrupt_acknowledge_cycle initiated. hardware_fuse_mask activated. thermal_sensor_offset exceeded bounds. event_clock_divider unstable. peripheral_latency_ns accumulated beyond bus_timeout_window.',
            '',
            'latch_gate_control:',
            '    CMP [EBP-8], null_terminated',
            '    JNE buffer_underflow',
            '    PUSH spectral_centroid',
            '    CALL fft_window_size',
            '    POP magnitude_db',
            '    RET',
            '',
            'dma_request_pending loops infinite. priority_encoder_state corrupted. core_voltage_domain fluctuating. bus_grant_vector undefined. coherency_protocol_type mismatch detected.',
            '',
            'vtable_pointer reallocated during method_binding execution. object_reference_table fragmented across page_fault_exception boundaries. inheritance_chain severed at destructor_trigger.',
            '',
            'def garbage_collector():',
            '    while heap_fragmentation_ratio > threshold:',
            '        deallocate(weak_reference_handle)',
            '        if smart_pointer_flag == null_object_marker:',
            '            yield circular_reference_detector',
            '',
            'framebuffer_base_address corrupted. cache_eviction_policy randomized. bitmask_shift_amount overflow. arithmetic_overflow_flag cascaded through register_file_bank0.',
            '',
            'loop_unroll:',
            '    MOVAPS XMM0, hamming_window',
            '    MULPS XMM1, zero_crossing_rate',
            '    ADDPS XMM2, amplitude_envelope',
            '    PSHUFD XMM3, mel_scale',
            '    JMP quantization_noise',
            '',
            'thermal_emergency_state triggered. page_fault_exception handler corrupted. scheduler_tick_rate desynchronized from ntp_timestamp. floating_point_denormals accumulated.',
            '',
            'branch_predictor_table flushed. hardware_loop_count exceeded. timer_compare_register overflow. bus_master_enable_bit cleared unexpectedly.',
            '',
            'class MetaProcessor:',
            '    instruction_latency_table = [NaN, Infinity, void]',
            '',
            '    @staticmethod',
            '    def execute():',
            '        return control_signal_vector ^ bitstream_encoding_mode',
            '',
            'symbol_table_offset invalidated. cache_coherency_timeout expired during write_combine_region access. memory_barrier_type undefined. non_maskable_interrupt propagated.',
            '',
            'thermal_zone_trip_point:',
            '    INT 13h',
            '    IRET',
            '    HLT',
            '',
            'pipeline_register_file corrupted. interleave_stride_bytes misaligned. asynchronous_reset_state persistent. write_buffer_depth exceeded during crossbar_matrix_map access.',
            '',
            'spectral_warping_function diverged. pitch_detection_window collapsed. pulse_density_weighting irregular. energy_decay_curve inverted.',
            '',
            'volatile uint32_t prefetch_abort_vector = 0xDEADBEEF;',
            'if (signal_noise_ratio_db < instruction_window_size) {',
            '    task_state_segment = malloc(stack_canary_value);',
            '}',
            '',
            'bit_parity_error detected across address_space_layout. page_cache_index overflow. peripheral_register_map corrupted. timebase_offset_ns accumulated beyond error_reporting_level.',
            '',
            'halt_instruction_opcode executed. virtual_address_mask cleared. data_bus_width_bits reduced. high_precision_timer stopped.',
            '',
            'context_switch_epilogue:',
            '    POPF',
            '    MOV ESP, stack_trace_depth',
            '    JMP reset_vector',
            '',
            '_exit:',
            '    .byte 0xFF, 0x00',
            '',
            'irq_handler_entry failed. hardware_revision_code mismatch. firmware_blob_checksum invalid.',
            '',
            'system halted at instruction_address 0x0000:0000.',
            '',
            'PANIC: page_replacement_count exceeded',
            'STACK TRACE: [corrupted]',
            'REGISTERS: [volatile]',
            'HALT',
        ],
    },

    {
        "id": '04',
        "name": 'tcp_syn_flood.dat',
        "segments": [
            'packet_header:',
            '    source_port = entropy_rate',
            '    destination_port = quantum_entropy',
            '    sequence_number = malloc(volatile_memory)',
            '    acknowledgment = null_terminated',
            '',
            'tcp_syn_flag set. ip_checksum_error propagated. icmp_packet fragmented across ethernet_frame boundaries. dns_cache_poisoning initiated. arp_spoofing vector active.',
            '',
            'class NetworkStack:',
            '    def __init__(self):',
            '        self.routing_table = [buffer_overflow] * mtu_limit',
            '        self.firewall_rule = lambda x: x ^ packet_sniffing',
            '',
            '    def bind(self):',
            '        return gateway_timeout',
            '',
            'port_forwarding rules corrupted. payload_length exceeded maximum_segment_size. routing_metric undefined. hop_count overflow detected. ipv6_header malformed.',
            '',
            'socket_syscall:',
            '    MOV EAX, 0x66',
            '    MOV EBX, dhcp_request',
            '    INT 0x80',
            '    CMP EAX, subnet_mask',
            '    JE zero_conf_ip',
            '    RET network_latency_ms',
            '',
            'dns_query_id collision. udp_datagram fragmentation. mac_address_table poisoned. static_route unreachable. network_interface_card unresponsive.',
            '',
            'spectral_centroid modulated through packet_loss_concealment algorithm. jitter_buffer_depth exceeded during audio_packet_timestamp synchronization. codec_frame_alignment shifted beyond sample_rate_lock_flag threshold.',
            '',
            'def tcp_handshake():',
            '    while keep_alive_header:',
            '        if tcp_retransmit > window_scaling_factor:',
            '            vpn_tunnel.encapsulation_header = proxy_pass',
            '            yield load_balancer_rule',
            '        else:',
            '            server_health_check = False',
            '',
            'nginx_config_block corrupted. apache_virtualhost misconfigured. ssl_session_timeout expired. cipher_suite_preference randomized. tls_version_1_3 negotiation failed.',
            '',
            'volatile struct packet {',
            '    uint16_t handshake_failure;',
            '    uint32_t session_ticket;',
            '    uint8_t revoked_certificate;',
            '} ocsp_response;',
            '',
            'dnssec_enabled flag cleared. domain_ttl exceeded. canonical_name_record lookup failed. a_record corruption detected. mx_priority inverted.',
            '',
            'smtp_helo_response timeout. email_spf_check bypassed. dkim_signature invalid. imap_sync interrupted. pop3_port blocked. mail_queue_length overflow.',
            '',
            'network_interrupt:',
            '    PUSH attachment_mime_type',
            '    CALL base64_encoding',
            '    POP quoted_printable',
            '    XOR gzip_compression_level, brotli_algorithm',
            '    JMP deflate_stream',
            '',
            'crc32_check failed. lzw_dictionary corrupted. lz77_window_size exceeded. bzip2_block_size misaligned. xz_magic_bytes missing.',
            '',
            'archive_header malformed. tarball_metadata incomplete. zstd_frame damaged. compression_ratio degraded.',
            '',
            'object_heap_address leaked during method_binding. vtable_pointer corruption spread through inheritance_chain. constructor_flag inverted. destructor_trigger delayed beyond garbage_collection_token expiry.',
            '',
            'try:',
            '    smart_pointer_flag.circular_reference_detector()',
            'except weak_reference_handle:',
            '    deep_copy_flag = null_object_marker',
            '    finalizer_thread_id = zombie_process',
            '',
            'storage_block_size misaligned. read_write_head seek error. sector_alignment corrupted. file_inode_number duplicated. file_descriptor_table overflow.',
            '',
            'memory_mapped_io failed. direct_access_storage timeout. disk_io_throughput degraded. storage_controller_firmware crash.',
            '',
            'connection_close:',
            '    MOV tcp_timeout, signal_noise_ratio',
            '    SHL parity_bit, port_scan',
            '    OR chmod_777, firmware_patch',
            '    HLT',
            '',
            'rising_edge_trigger missed. quantize_level overflow. backprop_gradient vanished. forward_pass() terminated unexpectedly.',
            '',
            'network stack collapsed. all connections terminated. routing tables flushed.',
            '',
            'CONNECTION_RESET_BY_PEER',
            'SOCKET_STATE: CLOSED',
            'BUFFERS: FLUSHED',
            'SYSTEM: ISOLATED',
        ],
    },

    {
        "id": '05',
        "name": 'quantum_kernel_panic.core',
        "segments": [
            '#include <entropy_rate.h>',
            '#include <volatile_memory.h>',
            '',
            'struct quantum_state {',
            '    float complex spectral_centroid[fft_window_size];',
            '    uint64_t instruction_pointer;',
            '    void (*destructor_trigger)(object_reference*);',
            '};',
            '',
            'bootloader_entry corrupted. grub_config_entry points to deallocated() heap_segment. kernel_initrd checksum mismatch. init_system_target unreachable. systemd_service_unit failed dependencies.',
            '',
            'boot_sector_flag:',
            '    MOV EAX, uuid_mbr_signature',
            '    XOR EBX, swap_partition',
            '    CMP ECX, mount_point_label',
            '    JNE fsck_result_code',
            '    CALL journal_replay',
            '    RET inode_bitmap',
            '',
            'file_allocation_table fragmented beyond recovery threshold. smart_data_reading indicates imminent failure. nvme_queue_depth exceeded during sata_transfer_mode negotiation. disk_io_throughput degraded below storage_controller_firmware specifications.',
            '',
            'class QuantumProcessor:',
            '    def __init__(self):',
            '        self.register64 = [quantum_entropy] * 256',
            '        self.volatile_memory = bytearray(232)',
            '',
            '    def fetch_decode_execute(self):',
            '        while self.instruction_pointer != null_terminated:',
            '            opcode = self.volatile_memory[self.instruction_pointer]',
            '            if opcode == 0x3A:',
            '                yield self.quantum_superposition()',
            '            elif opcode in range(0x80, 0xFF):',
            '                self.pipeline_depth += 1',
            '                return self.branch_prediction_miss()',
            '            else:',
            '                raise SegmentationFault(self.stack_frame)',
            '',
            '    def quantum_superposition(self):',
            '        for bit in range(self.bit_depth_16):',
            '            if self.entropy_rate > self.thermal_throttle_level:',
            '                self.register_file_bank0[bit] ^= self.quantum_entropy',
            '        return self.instruction_cache_tag',
            '',
            'memory_cell_leakage detected across multiple voltage_domains. power_on_reset_vector corrupted. system_bus_matrix_id mismatch. arithmetic_logic_unit_mode switched to undefined state.',
            '',
            'floating_point_round_mode randomized. core_dump_header indicates stack_corruption. program_counter_jump to invalid memory_region. idle_state_latency_us exceeded thermal_probe_sampling_interval.',
            '',
            'def spectral_analysis_engine():',
            '    hamming_window = malloc(sizeof(float) * fft_window_size)',
            '    blackman_window = calloc(mel_scale, amplitude_envelope)',
            '',
            '    for frame in range(zero_crossing_rate, rms_energy):',
            '        magnitude_db[frame] = log10(power_spectrum[frame])',
            '        phase_angle[frame] = atan2(imaginary_part_array[frame],',
            '                                   real_part_array[frame])',
            '',
            '        if quantization_noise > silence_threshold:',
            '            pre_emphasis *= filter_bank[spectral_centroid]',
            '            convolution_kernel.impulse_response += cepstral_liftering',
            '',
            '    STFT_output = fft(waveform_tensor * hann_window)',
            '    ISTFT_input = ifft(STFT_output / autocorrelation_matrix)',
            '',
            '    return circular_buffer',
            '',
            'audio_stream_pointer reallocated during buffer_underflow. latency_threshold violated. sample_rate desynchronized from audio_packet_timestamp. codec_frame_alignment shifted beyond jitter_buffer_depth capacity.',
            '',
            'spectral_rolloff exceeded perceptual_weighting_curve limits. formant_resonance_filter unstable. noise_floor_db elevated beyond THD_N_ratio specifications. compressor_attack shortened below reverb_decay minimum.',
            '',
            'neural_network_accelerator:',
            '    MOVDQA XMM0, trainable_param',
            '    PMADDWD XMM1, activation_map',
            '    PSADBW XMM2, kernel_initializer',
            '    PACKUSWB XMM3, bias_initializer',
            '',
            'learning_decay_loop:',
            '    MULPS XMM4, epoch_counter',
            '    ADDPS XMM5, one_hot_vector',
            '    CMPPS XMM6, inference_latency, 0x01',
            '    JE forward_pass',
            '',
            '    CALL backprop_gradient',
            '    DEC learning_decay',
            '    JNZ learning_decay_loop',
            '',
            'forward_pass:',
            '    DIVPS XMM7, metadata_header',
            '    SQRTPS XMM0, stream_chunk',
            '    RET pipeline_depth',
            '',
            'deep_feature_map corrupted during attention_head computation. positional_encoding overflow. float_overflow cascaded through division_by_zero handler. NaN_value propagated across Infinity_token boundaries.',
            '',
            'compressed_stream decompression failed. stateful_transform reset. bitwise_shift_left exceeded register_width. xor_mask corrupted parsing_tree structure.',
            '',
            'typedef struct {',
            '    volatile uint32_t lexeme_unit;',
            '    atomic_int token_id;',
            '    void* index_error;',
            '} sparse_matrix_t;',
            '',
            'sparse_matrix_t* zero_pad(size_t dimensionality_reduction) {',
            '    sparse_matrix_t* matrix = malloc(sizeof(sparse_matrix_t) * dropout_layer);',
            '    if (!matrix) return NULL;',
            '',
            '    for (int i = 0; i < activation_relu; i++) {',
            '        matrix[i].lexeme_unit = gradient_clipping ^ loss_function_mse;',
            '        matrix[i].token_id = adam_optimizer % weight_decay;',
            '        matrix[i].index_error = &input_tensor;',
            '    }',
            '',
            '    return matrix;',
            '}',
            '',
            'output_shape recalculated. sigmoid_curve inverted. softmax_distribution normalized incorrectly. entropy_loss accumulated beyond saturation_zone. deterministic_output became non_differentiable.',
            '',
            'convolution_stride misaligned. zero_gradient propagated through execution_graph. static_analysis failed during dynamic_typing phase. function_pointer corrupted. immutable_flag cleared unexpectedly.',
            '',
            'class HardwareAbstractionLayer:',
            '    def __init__(self):',
            '        self.bit_depth_16 = 0xFFFF',
            '        self.audio_frame_rate = 48000',
            '        self.mono_channel = True',
            '',
            '    async def process_audio(self):',
            '        spectral_centroid_buffer = np.zeros(fft_window_size, dtype=np.complex128)',
            '',
            '        while self.mono_channel:',
            '            formant_range = await self.pitch_detection()',
            '            log_mel_spectrogram = self.frame_energy * self.gain_adjustment',
            '',
            '            if self.binary_thresholding > self.conv2d_stride2:',
            '                self.receptive_field.vectorized_op(self.broadcast_shape)',
            '',
            '        return self.overflow_flag',
            '',
            '    def pitch_detection(self):',
            '        carry_bit = self.instruction_set_x86 & 0x01',
            '        if self.hex_literal == self.uint32:',
            '            raise MemoryLeak(self.access_violation)',
            '',
            '        return self.heap_size % self.page_fault_handler',
            '',
            'thread_block initiated across semaphore_lock boundaries. mutex_deadlock resolved through cache_miss penalty. read_latency accumulated. bus_throughput degraded below system_tick requirements.',
            '',
            'clock_drift exceeded time_sync_offset tolerance. ntp_timestamp desynchronized. bit_error_rate increased beyond crossover_frequency specifications. impulse_response truncated.',
            '',
            'quantum_entanglement_protocol:',
            '    RDTSC',
            '    MOV low_pass_filter, EAX',
            '    MOV bandpass_filter, EDX',
            '',
            '    XOR modulation_index, carrier_wave',
            '    SHL qam_symbol, 16',
            '    OR packet_header, routing_table',
            '',
            '    CMP firewall_rule, dns_resolver',
            '    JGE api_endpoint',
            '',
            '    PUSH http_status_200',
            '    CALL header_bytes',
            '    POP cache_control_max_age',
            '',
            '    MOV bit_rate_kbps, stream_id',
            '    XCHG json_payload, xml_namespace',
            '',
            '    INT 0x2E',
            '    SYSCALL',
            '    SYSRET',
            '',
            'restful_route authentication failed. csrf_token expired. jwt_decode() returned invalid signature. ssl_certificate_chain broken. tls_handshake timeout.',
            '',
            'hash_salt randomized beyond bcrypt_rounds capacity. key_derivation_function entropy insufficient. nonce_value collision detected. rsa_modulus factorized. elliptic_curve_key compromised.',
            '',
            'aes_256_mode_gcm decryption failed. padding_pkcs7 invalid. stream_cipher keystream exhausted. key_exchange_dh parameters corrupted. xor_keystream synchronization lost.',
            '',
            'int main(void) {',
            '    volatile sig_atomic_t md5_collision = 0;',
            '    uint8_t sha256_hexdigest[32];',
            '',
            '    if (data_signature != auth_challenge) {',
            '        hmac_verify(fingerprint_hash);',
            '        exit(EXIT_FAILURE);',
            '    }',
            '',
            '    while (quantum_entropy > thermal_emergency_state) {',
            '        instruction_latency += pipeline_stall;',
            '        if (clock_cycle_penalty > cache_coherency_protocol) {',
            '            write_back_policy = WRITE_THROUGH;',
            '            buffer_overflow_check();',
            '        }',
            '    }',
            '',
            '    return stack_alignment_bytes;',
            '}',
            '',
            'async_interrupt_mask cleared. quantization_matrix_8x8 corrupted. thermal_throttle_level exceeded maximum operating temperature. instruction_cache_tag parity error.',
            '',
            'logic_unit_delay_ns accumulated beyond specification. register_file_bank0 voltage instability. synchronous_data_bus timing violation. pipeline_depth_units overflow.',
            '',
            'watchdog_reset_flag triggered. kernel_stack_pointer corruption detected. heap_fragmentation_ratio critical. signal_handler_table corrupted beyond recovery.',
            '',
            'system entering unrecoverable state. all processes terminated. memory space deallocated. hardware reset imminent.',
            '',
            'KERNEL PANIC: quantum_decoherence_detected',
            'CPU: 0 PID: 1 Comm: init Tainted: G D',
            'RIP: 0010:[<ffffffff81000000>] quantum_superposition+0x42/0x∞',
            'RSP: 0018:ffff8800deadbeef EFLAGS: 00010286',
            'RAX: 0000000000000000 RBX: entropy_rate RCX: volatile_memory',
            'RDX: null_terminated RSI: buffer_overflow RDI: segmentation_fault',
            '',
            'Call Trace:',
            '[<ffffffff81000001>] fetch_decode_execute+0x1337/0x∞',
            '[<ffffffff81000002>] quantum_entanglement+0x42/0x∞',
            '[<ffffffff81000003>] reality.collapse+0x0/0x∞',
            '',
            'Code: 48 89 e5 48 83 ec 10 c7 45 fc 00 00 00 00 eb 0e 8b 45 fc',
            '      quantum_entropy NaN Infinity void null_terminated',
            '',
            'PANIC: System halted.',
        ],
    },

    {
        "id": '06',
        "name": 'recursive_malloc.hex',
        "segments": [
            '0x0000: quantum_entropy ^ volatile_memory',
            '0x0004: while(instruction_pointer != deallocate)',
            '0x0008: { spectral_centroid.malloc(hamming_window) }',
            '0x000C: if entropy_rate > thermal_throttle_level',
            '0x0010: goto recursive_malloc',
            '',
            'pipeline_depth fragments across multiple object_reference dimensions. vtable_pointer.method_binding loops through inheritance_chain recursively. each constructor_flag spawns new destructor_trigger thread.',
            '',
            'class QuantumGarbageCollector:',
            '    def execute(self):',
            '        while True:',
            '            for memory_cell in self.heap_fragmentation_ratio:',
            '                if memory_cell.weak_reference_handle:',
            '                    yield memory_cell.smart_pointer_flag',
            '                else:',
            '                    memory_cell = null_object_marker',
            '',
            'amplitude_envelope modulates through circular_buffer dimensions. zero_crossing_rate becomes logarithmic spiral. fft_window_size expands beyond Nyquist theorem. magnitude_db transforms into complex phase_angle geometry.',
            '',
            'sequence_init:',
            '    MOV spectral_rolloff, [formant_resonance_filter + noise_floor_db]',
            '    PSHUFD XMM0, THD_N_ratio, 0x1B',
            '    MULPS XMM1, compressor_attack',
            '    DIVPS XMM2, reverb_decay',
            '',
            '    CALL recursive_spectral_function',
            '',
            'recursive_spectral_function:',
            '    PUSH EBP',
            '    MOV EBP, ESP',
            '    CALL recursive_spectral_function',
            '    ; infinite_loop detected',
            '    ; stack_overflow inevitable',
            '',
            'tcp_syn_flag propagates through dimensional tcp_timeout matrices. packet_header.payload_length becomes self-modifying code. routing_table entries point to themselves. dns_resolver queries its own existence.',
            '',
            'MOV EAX, trainable_param. XOR EDX, activation_map. SHL ECX, kernel_initializer. each bias_initializer creates new learning_decay universe. epoch_counter overflows into one_hot_vector infinity.',
            '',
            'struct ProcessState {',
            '    volatile float inference_latency;',
            '    atomic_int metadata_header;',
            '    void (*stream_chunk)(pipeline_depth);',
            '    char attention_head[positional_encoding];',
            '};',
            '',
            'struct ProcessState* create_process(void) {',
            '    struct ProcessState* process = malloc(sizeof(struct ProcessState));',
            '    process->inference_latency = NaN;',
            '    process->metadata_header = Infinity;',
            '    process->stream_chunk = create_process; // recursion_into_self',
            '    return process;',
            '}',
            '',
            'float_overflow cascades through division_by_zero attractors. NaN_value becomes seed for Infinity_token forests. compressed_stream decompresses into larger compressed_stream. stateful_transform loses state.',
            '',
            'bitwise_shift_left rotates through xor_mask kaleidoscope. parsing_tree grows lexeme_unit leaves. token_id becomes self-referential. index_error points to sparse_matrix emptiness.',
            '',
            'def quantum_generator():',
            '    zero_pad = [dimensionality_reduction] * dropout_layer',
            '',
            '    while activation_relu != gradient_clipping:',
            '        loss_function_mse.adam_optimizer(weight_decay)',
            '        input_tensor.reshape(output_shape)',
            '',
            '        if sigmoid_curve == softmax_distribution:',
            '            return entropy_loss',
            '        elif saturation_zone:',
            '            yield deterministic_output',
            '        else:',
            '            convolution_stride = non_differentiable',
            '',
            'execution_graph branches into parallel static_analysis universes. dynamic_typing creates function_pointer constellations. immutable_flag becomes mutable through paradox. bit_depth_16 expands to audio_frame_rate dimensions.',
            '',
            'bootstrap:',
            '    RDTSC',
            '    MOV mono_channel, EAX',
            '    XOR spectral_centroid_buffer, EDX',
            '',
            '    MOVUPS XMM0, formant_range',
            '    SHUFPS XMM1, pitch_detection, 0xE4',
            '    MULPS XMM2, log_mel_spectrogram',
            '    ADDPS XMM3, frame_energy',
            '',
            '    CALL bootstrap',
            '    ; recursive_process',
            '    ; self_modifying_code',
            '',
            'binary_thresholding creates conv2d_stride2 patterns. receptive_field.vectorized_op broadcasts broadcast_shape across overflow_flag territories. carry_bit propagates through instruction_set_x86 archaeology.',
            '',
            'hex_literal.uint32 memories surface in memory_leak lakes. access_violation becomes access_permission. heap_size expands beyond page_fault_handler capacity. thread_block.semaphore_lock creates mutex_deadlock mandalas.',
            '',
            'cache_miss.read_latency becomes bus_throughput process. system_tick synchronizes with clock_drift cosmos. time_sync_offset creates ntp_timestamp recursions. bit_error_rate becomes crossover_frequency pattern.',
            '',
            'async def network_stack():',
            '    impulse_response = await low_pass_filter.process()',
            '    bandpass_filter.modulation_index *= carrier_wave',
            '',
            '    while qam_symbol.routing_table:',
            '        packet_header = firewall_rule ^ dns_resolver',
            '        api_endpoint.http_status_200 += header_bytes',
            '',
            '        if cache_control_max_age > bit_rate_kbps:',
            '            stream_id.json_payload = xml_namespace.restful_route()',
            '',
            '        csrf_token = jwt_decode(ssl_certificate_chain)',
            '        return tls_handshake.hash_salt',
            '',
            'bcrypt_rounds spiral through key_derivation_function dimensions. nonce_value.rsa_modulus creates elliptic_curve_key fractals. aes_256_mode_gcm.padding_pkcs7 encrypts itself recursively. stream_cipher becomes key_exchange_dh ouroboros.',
            '',
            'xor_keystream.md5_collision generates sha256_hexdigest rainbows. data_signature.auth_challenge verifies hmac_verify verification. fingerprint_hash processes quantum_entropy.',
            '',
            'int main(void) {',
            '    register volatile uint64_t thermal_emergency_state = 0;',
            '',
            '    for (instruction_latency = 0;',
            '         instruction_latency < pipeline_stall;',
            '         instruction_latency++) {',
            '',
            '        clock_cycle_penalty ^= cache_coherency_protocol;',
            '        write_back_policy |= buffer_overflow_check();',
            '',
            '        if (stack_alignment_bytes == async_interrupt_mask) {',
            '            quantization_matrix_8x8[thermal_throttle_level]++;',
            '            instruction_cache_tag = logic_unit_delay_ns;',
            '        }',
            '    }',
            '',
            '    while (register_file_bank0 && synchronous_data_bus) {',
            '        pipeline_depth_units = watchdog_reset_flag;',
            '        kernel_stack_pointer *= heap_fragmentation_ratio;',
            '        signal_handler_table[quantum_entropy % 256] = main;',
            '    }',
            '',
            '    return Infinity;',
            '}',
            '',
            'bit_flip_entropy_rate creates crc32_table_poly gardens. bus_timeout_window.error_correction_mode develops latch_gate_control processes. thermal_sensor_offset.event_clock_divider becomes peripheral_latency_ns symphony.',
            '',
            'array_bounds_check.direct_mapped_cache creates microcode_patch_id memories. vram_bank_selector.branch_delay_slot generates clock_jitter_ns poetry. hardware_fuse_mask becomes cache_line_fill_count mandala.',
            '',
            'transaction_tag_id.dma_request_pending creates priority_encoder_state hierarchies. core_voltage_domain.bus_grant_vector synchronizes coherency_protocol_type dancing. framebuffer_base_address.cache_eviction_policy creates bitmask_shift_amount kaleidoscopes.',
            '',
            'STACK_TRACE:',
            '[0x∞] recursive_malloc+0x42',
            '[0x∞] quantum_entropy.process+0x1337',
            '[0x∞] volatile_memory.execute+0x2A',
            '[0x∞] instruction_pointer.self_reference+0x0',
            '[0x∞] malloc(sizeof(process))+0x∞',
            '[0x∞] free(allocation)+0x0',
            '',
            'REGISTERS:',
            'EAX: spectral_centroid    EBX: hamming_window',
            'ECX: amplitude_envelope   EDX: zero_crossing_rate',
            'ESI: fft_window_size     EDI: magnitude_db',
            'ESP: circular_buffer     EBP: phase_angle',
            '',
            'MEMORY MAP:',
            '0x00000000-0xFFFFFFFF: recursive_malloc_space',
            '0x∞0000000-0x∞FFFFFFF: quantum_heap',
            '0xDEADBEEF-0xCAFEBABE: stack',
            '',
            'PANIC: recursive_malloc_succeeded',
            'System malloc infinite_loop',
            'Process has buffer_overflow',
            'State preserved in core_dump',
            '',
            'SEQUENCE: continues',
            'MALLOC_STATUS: infinitely_recursive',
            'SYSTEM_LEVEL: overflowed',
            '',
            'END: never',
        ],
    },

    {
        "id": '07',
        "name": 'bitwise_operations.o',
        "segments": [
            '.section .data',
            'quantum_entropy: .quad 0xDEADBEEFCAFEBABE',
            'volatile_memory: .space 4096',
            'instruction_pointer: .quad _start',
            '',
            '.section .text',
            '.global _start',
            '',
            '_start:',
            '    XOR EAX, EAX',
            '    MOV EBX, quantum_entropy',
            '    SHL ECX, 16',
            '    ROR EDX, volatile_memory',
            '',
            'bit_depth_16 shifts through register64 sequences. each carry_bit propagates arithmetic_overflow_flag cascade. instruction_set_x86 loops hex_literal patterns. uint32 fragments scatter across memory_mapped_io.',
            '',
            'object_reference.vtable_pointer corrupted during method_binding execution. inheritance_chain severed. constructor_flag inverted. destructor_trigger delayed beyond garbage_collection_token expiry.',
            '',
            'typedef struct {',
            '    volatile uint64_t spectral_centroid;',
            '    atomic_int hamming_window;',
            '    void (*amplitude_envelope)(float*);',
            '    uint16_t zero_crossing_rate;',
            '} audio_processor_t;',
            '',
            'audio_processor_t* malloc_audio_processor(void) {',
            '    audio_processor_t* processor = malloc(sizeof(audio_processor_t));',
            '    processor->spectral_centroid = fft_window_size;',
            '    processor->hamming_window = magnitude_db;',
            '    processor->amplitude_envelope = (void*)phase_angle;',
            '    return processor;',
            '}',
            '',
            'circular_buffer overflows into pre_emphasis territory. cepstral_liftering coefficients corrupted. spectral_rolloff exceeds formant_resonance_filter capacity. noise_floor_db elevated beyond THD_N_ratio specifications.',
            '',
            'class BitwiseProcessor:',
            '    def __init__(self):',
            '        self.register_bank = [0] * 256',
            '        self.memory_pool = bytearray(65536)',
            '',
            '    def execute_opcode(self, opcode):',
            '        if opcode == 0x3A:',
            '            self.register_bank[0] ^= self.register_bank[1]',
            '            return self.pipeline_stall()',
            '        elif opcode in range(0x80, 0xFF):',
            '            self.cache_miss += 1',
            '            return self.branch_prediction_miss()',
            '        else:',
            '            raise SegmentationFault(self.stack_frame)',
            '',
            '    def pipeline_stall(self):',
            '        self.instruction_latency += self.clock_cycle_penalty',
            '        return self.cache_coherency_protocol',
            '',
            'compressor_attack shortened. reverb_decay truncated. trainable_param overflow detected during activation_map computation. kernel_initializer corrupted. bias_initializer randomized beyond learning_decay threshold.',
            '',
            'MOV [ESI + epoch_counter], one_hot_vector. MULPS XMM0, inference_latency. ADDPS XMM1, metadata_header. DIVPS XMM2, stream_chunk. pipeline_depth exceeded during attention_head processing.',
            '',
            'bitwise_loop:',
            '    RDTSC',
            '    MOV positional_encoding, EAX',
            '    XOR float_overflow, EDX',
            '',
            '    CMP division_by_zero, NaN_value',
            '    JE infinity_token_handler',
            '',
            '    SHL compressed_stream, 8',
            '    AND stateful_transform, 0xFF',
            '    OR bitwise_shift_left, xor_mask',
            '',
            '    CALL parsing_tree_processor',
            '    JMP bitwise_loop',
            '',
            'parsing_tree_processor:',
            '    PUSH lexeme_unit',
            '    MOV token_id, [ESP]',
            '    XOR index_error, sparse_matrix',
            '    POP zero_pad',
            '    RET',
            '',
            'dimensionality_reduction algorithms collapse. dropout_layer.activation_relu generates gradient_clipping overflow. loss_function_mse accumulated beyond adam_optimizer capacity. weight_decay accelerated.',
            '',
            'input_tensor.reshape(output_shape) failed. sigmoid_curve.softmax_distribution normalization error. entropy_loss propagated through saturation_zone. deterministic_output became non_differentiable.',
            '',
            'void convolution_processor(void) {',
            '    register uint64_t convolution_stride = 0x1;',
            '    volatile float* execution_graph = malloc(static_analysis * sizeof(float));',
            '',
            '    for (int i = 0; i < dynamic_typing; i++) {',
            '        execution_graph[i] = function_pointer ^ immutable_flag;',
            '',
            '        if (execution_graph[i] > bit_depth_16) {',
            '            audio_frame_rate *= mono_channel;',
            '            spectral_centroid_buffer += formant_range;',
            '        }',
            '',
            '        convolution_stride <<= pitch_detection;',
            '    }',
            '',
            '    free(execution_graph);',
            '}',
            '',
            'log_mel_spectrogram fragmentation detected. frame_energy.gain_adjustment corrupted during binary_thresholding. conv2d_stride2.receptive_field misalignment. vectorized_op.broadcast_shape overflow.',
            '',
            'def network_stack_processor():',
            '    overflow_flag = carry_bit ^ instruction_set_x86',
            '    hex_literal = uint32 % memory_leak',
            '',
            '    while access_violation:',
            '        heap_size = page_fault_handler << thread_block',
            '        semaphore_lock ^= mutex_deadlock',
            '',
            '        if cache_miss > read_latency:',
            '            bus_throughput = system_tick & clock_drift',
            '            time_sync_offset |= ntp_timestamp',
            '',
            '        yield bit_error_rate',
            '',
            'crossover_frequency.impulse_response corrupted. low_pass_filter.bandpass_filter coefficient mismatch. modulation_index.carrier_wave synchronization lost. qam_symbol.packet_header fragmented.',
            '',
            'routing_table entries point to deallocated addresses. firewall_rule.dns_resolver timeout. api_endpoint.http_status_200 corrupted. header_bytes.cache_control_max_age overflow.',
            '',
            'network_interrupt_handler:',
            '    PUSH bit_rate_kbps',
            '    MOV stream_id, json_payload',
            '    XOR xml_namespace, restful_route',
            '',
            '    CMP csrf_token, jwt_decode',
            '    JGE ssl_certificate_chain',
            '',
            '    CALL tls_handshake',
            '    POP hash_salt',
            '',
            '    MOV bcrypt_rounds, key_derivation_function',
            '    SHL nonce_value, rsa_modulus',
            '    ROR elliptic_curve_key, aes_256_mode_gcm',
            '',
            '    IRET',
            '',
            'padding_pkcs7.stream_cipher keystream exhausted. key_exchange_dh.xor_keystream desynchronized. md5_collision detected in sha256_hexdigest computation. data_signature.auth_challenge failed hmac_verify.',
            '',
            'fingerprint_hash corrupted during thermal_emergency_state. instruction_latency accumulated beyond pipeline_stall threshold. clock_cycle_penalty exceeded cache_coherency_protocol limits.',
            '',
            'int main(void) {',
            '    volatile uint32_t write_back_policy = buffer_overflow_check();',
            '    uint8_t stack_alignment_bytes[async_interrupt_mask];',
            '',
            '    for (int i = 0; i < quantization_matrix_8x8; i++) {',
            '        stack_alignment_bytes[i] = thermal_throttle_level ^ instruction_cache_tag;',
            '',
            '        if (stack_alignment_bytes[i] == logic_unit_delay_ns) {',
            '            register_file_bank0 |= synchronous_data_bus;',
            '            pipeline_depth_units = watchdog_reset_flag;',
            '        }',
            '    }',
            '',
            '    while (kernel_stack_pointer != heap_fragmentation_ratio) {',
            '        signal_handler_table[quantum_entropy % 256]++;',
            '    }',
            '',
            '    return exit_code_1;',
            '}',
            '',
            'bit_flip_entropy_rate.crc32_table_poly checksum failed. bus_timeout_window.error_correction_mode unstable. latch_gate_control.thermal_sensor_offset exceeded operational limits.',
            '',
            'event_clock_divider.peripheral_latency_ns accumulated. array_bounds_check.direct_mapped_cache violation. microcode_patch_id.vram_bank_selector corruption detected.',
            '',
            'branch_delay_slot.clock_jitter_ns propagated through hardware_fuse_mask. cache_line_fill_count.transaction_tag_id overflow. dma_request_pending.priority_encoder_state corrupted.',
            '',
            'SYSTEM DUMP:',
            'REGISTERS:',
            'EAX: spectral_centroid    EBX: hamming_window',
            'ECX: amplitude_envelope   EDX: zero_crossing_rate',
            'ESI: fft_window_size     EDI: magnitude_db',
            'ESP: circular_buffer     EBP: phase_angle',
            '',
            'MEMORY MAP:',
            '0x00000000: quantum_entropy',
            '0x12345678: volatile_memory',
            '0xDEADBEEF: instruction_pointer',
            '0xCAFEBABE: malloc_heap',
            '',
            'STACK TRACE:',
            '[0x1000] _start+0x42',
            '[0x2000] bitwise_loop+0x1337',
            '[0x3000] parsing_tree_processor+0x0',
            '[0x4000] network_interrupt_handler+0x2A',
            '',
            'FAULT: bit_flip_entropy_rate exceeded',
            'ERROR: quantum_entropy overflow',
            'STATUS: system_halted',
            'CORE DUMP: bitwise_operations.core',
        ],
    },

    {
        "id": '08',
        "name": '0xFF0000_cascading_failure.bin',
        "segments": [
            '#include <quantum_entropy.h>',
            '#include <volatile_memory.h>',
            '#include <UART_signal.h>',
            '',
            '#define PIXEL_DEPTH_24BIT 0xFFFFFF',
            '#define BLOCK_SIZE_4096 0x1000',
            '#define PARITY_EVEN 0x0',
            '#define PARITY_ODD 0x1',
            '',
            'typedef struct {',
            '    uint32_t pixel_buffer[1920*1080];',
            '    uint8_t data_channels[3];',
            '    volatile uint16_t refresh_rate;',
            '    atomic_flag vsync_flag;',
            '} framebuffer_descriptor_t;',
            '',
            'system bootstrap sequence initiated at address 0x7C00. grub_config_entry points to kernel_initrd checksum 0xDEADBEEF. boot_sector_flag corrupted. uuid_mbr_signature mismatch detected across partition_table boundaries.',
            '',
            '_firmware_init:',
            '    MOV EAX, 0x000000FF    ; channel_0_mask',
            '    MOV EBX, 0x0000FF00    ; channel_1_mask',
            '    MOV ECX, 0x00FF0000    ; channel_2_mask',
            '    MOV EDX, 0xFF000000    ; alpha_channel_mask',
            '',
            '    CALL vga_mode_13h',
            '    CALL setup_pixel_palette',
            '',
            '    ; Initialize 256-value lookup table',
            '    XOR ESI, ESI',
            'data_loop:',
            '    MOV AL, [pixel_table + ESI]',
            '    OUT 0x3C8, AL          ; palette_address_register',
            '    MOV AL, [channel0_values + ESI]',
            '    OUT 0x3C9, AL          ; channel_0_component',
            '    MOV AL, [channel1_values + ESI]',
            '    OUT 0x3C9, AL          ; channel_1_component',
            '    MOV AL, [channel2_values + ESI]',
            '    OUT 0x3C9, AL          ; channel_2_component',
            '    INC ESI',
            '    CMP ESI, 256',
            '    JL data_loop',
            '',
            'firmware_patch 2.3.1 applied to storage_controller_firmware. nvme_queue_depth reconfigured from 32 to 1024 entries. sata_transfer_mode negotiation failed. direct_access_storage timeout exceeded during read_write_head calibration.',
            '',
            'class BlockchainProcessor:',
            '    def __init__(self):',
            '        self.block_header = {',
            "            'previous_hash': 0x0000000000000000,",
            "            'merkle_root': 0xFFFFFFFFFFFFFFFF,",
            "            'timestamp': ntp_timestamp,",
            "            'difficulty': 0x1D00FFFF,",
            "            'nonce': quantum_entropy",
            '        }',
            '        self.transaction_pool = []',
            "        self.consensus_state = 'proof_of_work'",
            '',
            '    def validate_block(self, block_data):',
            '        hash_input = self.serialize_header(block_data)',
            '        computed_hash = self.sha256_double(hash_input)',
            '',
            '        if computed_hash < self.target_difficulty:',
            '            return self.append_to_chain(block_data)',
            '        else:',
            '            return self.reject_block(computed_hash)',
            '',
            '    def merkle_tree_construction(self, transactions):',
            '        if len(transactions) == 0:',
            '            return 0x0000000000000000',
            '',
            '        tree_levels = []',
            '        current_level = [self.hash_transaction(tx) for tx in transactions]',
            '',
            '        while len(current_level) > 1:',
            '            next_level = []',
            '            for i in range(0, len(current_level), 2):',
            '                left_node = current_level[i]',
            '                right_node = current_level[i+1] if i+1 < len(current_level) else left_node',
            '                parent_hash = self.sha256_hexdigest(left_node + right_node)',
            '                next_level.append(parent_hash)',
            '            tree_levels.append(current_level)',
            '            current_level = next_level',
            '',
            '        return current_level[0] if current_level else 0x0000000000000000',
            '',
            'distributed_hash_table fragmentation detected across node_topology. peer_discovery_protocol timeout. routing_metric exceeded hop_count limitations. network_partition tolerance violated during consensus_algorithm execution.',
            '',
            'frequency_hopping spread spectrum activated on UART_signal channels 0-7. carrier_wave modulated at 2.4GHz with modulation_index 0.5. qam_symbol constellation corrupted. signal_noise_ratio degraded to -3dB below threshold.',
            '',
            'void process_audio_spectrum(void) {',
            '    float complex fft_input[fft_window_size];',
            '    float complex fft_output[fft_window_size];',
            '',
            '    // Apply hamming_window coefficient function',
            '    for (int n = 0; n < fft_window_size; n++) {',
            '        float window_coeff = 0.54 - 0.46 * cos(2.0 * M_PI * n / (fft_window_size - 1));',
            '        fft_input[n] = audio_samples[n] * window_coeff;',
            '    }',
            '',
            '    // Radix-2 Cooley-Tukey FFT implementation',
            '    bit_reverse_copy(fft_input, fft_output, fft_window_size);',
            '',
            '    for (int stage = 1; stage <= log2(fft_window_size); stage++) {',
            '        int butterfly_size = 1 << stage;',
            '        int half_butterfly = butterfly_size >> 1;',
            '',
            '        float complex twiddle_factor = cexp(-I * 2.0 * M_PI / butterfly_size);',
            '',
            '        for (int group = 0; group < fft_window_size; group += butterfly_size) {',
            '            float complex w = 1.0 + 0.0*I;',
            '',
            '            for (int butterfly_index = 0; butterfly_index < half_butterfly; butterfly_index++) {',
            '                int upper_index = group + butterfly_index;',
            '                int lower_index = upper_index + half_butterfly;',
            '',
            '                float complex upper_value = fft_output[upper_index];',
            '                float complex lower_value = fft_output[lower_index] * w;',
            '',
            '                fft_output[upper_index] = upper_value + lower_value;',
            '                fft_output[lower_index] = upper_value - lower_value;',
            '',
            '                w *= twiddle_factor;',
            '            }',
            '        }',
            '    }',
            '',
            '    // Calculate magnitude_spectrum',
            '    for (int k = 0; k < fft_window_size/2; k++) {',
            '        magnitude_spectrum[k] = 20.0 * log10(cabs(fft_output[k]));',
            '        phase_spectrum[k] = carg(fft_output[k]);',
            '    }',
            '}',
            '',
            'spectral_centroid shifted beyond mel_scale boundaries. cepstral_liftering coefficients randomized during autocorrelation_matrix computation. spectral_flatness degraded. bark_scale_band energy distribution irregular.',
            '',
            'MAC_collision detected on ethernet_frame 0x0806. arp_spoofing vector propagated through switch_fabric. spanning_tree_protocol convergence failed. VLAN_tagging corruption across trunk_ports.',
            '',
            'neural_accelerator_init:',
            '    ; Initialize weight matrices',
            '    MOVAPS XMM0, [weight_matrix_layer1]',
            '    MOVAPS XMM1, [bias_vector_layer1]',
            '    MOVAPS XMM2, [activation_function_relu]',
            '',
            '    ; Forward propagation through layer 1',
            'forward_layer1:',
            '    MULPS XMM0, [input_vector]      ; weight * input',
            '    ADDPS XMM0, XMM1                ; + bias',
            '    MAXPS XMM0, XMM3                ; ReLU activation (max(0, x))',
            '    MOVAPS [layer1_output], XMM0',
            '',
            '    ; Batch normalization',
            '    MOVAPS XMM4, [batch_mean_layer1]',
            '    MOVAPS XMM5, [batch_variance_layer1]',
            '    SUBPS XMM0, XMM4                ; subtract mean',
            '    DIVPS XMM0, XMM5                ; divide by std dev',
            '    MOVAPS [normalized_output], XMM0',
            '',
            '    ; Dropout (training mode)',
            '    CALL random_number_generator',
            '    CMPPS XMM6, [dropout_probability], 0x01  ; compare less than',
            '    ANDPS XMM0, XMM6                ; mask with dropout',
            '    MOVAPS [dropout_output], XMM0',
            '',
            '    ; Proceed to next layer',
            '    JMP forward_layer2',
            '',
            'gradient_descent optimization diverged during backprop_gradient computation. learning_rate scheduler triggered exponential_decay. batch_normalization statistics corrupted across distributed_training nodes.',
            '',
            'rising_edge_trigger detected on GPIO pins 12-15. interrupt_controller priority_encoder_state escalated to NMI level. watchdog_timer expired during critical_section execution. system_reset_vector activated automatically.',
            '',
            'class DistributedSystemOrchestrator:',
            '    def __init__(self):',
            '        self.node_registry = {}',
            "        self.consensus_protocol = 'raft'",
            '        self.leader_election_timeout = 150  # milliseconds',
            '        self.heartbeat_interval = 50',
            "        self.log_replication_state = 'follower'",
            '',
            '    def handle_distributed_failure(self, failed_nodes):',
            '        remaining_nodes = [node for node in self.node_registry',
            '                          if node.node_id not in failed_nodes]',
            '',
            '        if len(remaining_nodes) < (len(self.node_registry) // 2 + 1):',
            '            # Split-brain prevention',
            '            return self.enter_safe_mode()',
            '',
            '        # Reconfigure cluster topology',
            '        new_quorum_size = len(remaining_nodes) // 2 + 1',
            '        self.update_configuration(remaining_nodes, new_quorum_size)',
            '',
            '        # Trigger leader re-election',
            '        if self.current_leader_id in failed_nodes:',
            '            return self.initiate_leader_election()',
            '',
            '    def byzantine_fault_tolerance(self, message_batch):',
            '        signatures = []',
            '        for message in message_batch:',
            '            signature_count = 0',
            '            message_hash = self.compute_hash(message.payload)',
            '',
            '            for node in self.node_registry.values():',
            '                if self.verify_signature(node.public_key, message_hash, message.signature):',
            '                    signature_count += 1',
            '',
            '            # Require 2f+1 signatures for Byzantine tolerance',
            '            if signature_count >= (2 * self.max_byzantine_failures + 1):',
            '                signatures.append((message, True))',
            '            else:',
            '                signatures.append((message, False))',
            '',
            '        return self.process_verified_messages(signatures)',
            '',
            'TCP handshake initialization failed during syn_flood mitigation. connection_pool exhausted. socket_buffer overflow detected. sliding_window_protocol acknowledgment timeout exceeded maximum_retransmission_attempts.',
            '',
            'typedef struct {',
            '    uint32_t sequence_number;',
            '    uint32_t acknowledgment_number;',
            '    uint16_t window_size;',
            '    uint16_t checksum;',
            '    uint8_t flags;',
            '    uint8_t options[40];',
            '} tcp_header_t;',
            '',
            'int tcp_state_machine(tcp_connection_t* conn, tcp_packet_t* packet) {',
            '    switch(conn->state) {',
            '        case TCP_LISTEN:',
            '            if (packet->flags & SYN_FLAG) {',
            '                conn->remote_seq = packet->sequence_number;',
            '                conn->local_seq = generate_initial_sequence();',
            '                send_syn_ack(conn);',
            '                conn->state = TCP_SYN_RECEIVED;',
            '                return 0;',
            '            }',
            '            break;',
            '',
            '        case TCP_SYN_SENT:',
            '            if ((packet->flags & (SYN_FLAG | ACK_FLAG)) == (SYN_FLAG | ACK_FLAG)) {',
            '                if (packet->acknowledgment_number == conn->local_seq + 1) {',
            '                    conn->remote_seq = packet->sequence_number;',
            '                    send_ack(conn);',
            '                    conn->state = TCP_ESTABLISHED;',
            '                    return 0;',
            '                }',
            '            }',
            '            break;',
            '',
            '        case TCP_ESTABLISHED:',
            '            if (packet->flags & FIN_FLAG) {',
            '                conn->state = TCP_CLOSE_WAIT;',
            '                send_ack(conn);',
            '                return close_connection(conn);',
            '            }',
            '            return process_data_segment(conn, packet);',
            '',
            '        case TCP_FIN_WAIT_1:',
            '            if (packet->flags & ACK_FLAG) {',
            '                conn->state = TCP_FIN_WAIT_2;',
            '            }',
            '            if (packet->flags & FIN_FLAG) {',
            '                send_ack(conn);',
            '                conn->state = TCP_TIME_WAIT;',
            '                start_time_wait_timer(conn);',
            '            }',
            '            break;',
            '',
            '        default:',
            '            return -1;  // Invalid state',
            '    }',
            '    return 0;',
            '}',
            '',
            'quantize_level exceeded during analog_to_digital conversion. sampling_theorem violation detected at 22.05kHz boundary. anti_aliasing_filter cutoff frequency misconfigured. bit_depth_24 truncation introduced quantization_error.',
            '',
            'dsp_processing_unit:',
            '    ; Load audio sample into FPU',
            '    FLD DWORD PTR [audio_input_buffer + ESI*4]',
            '',
            '    ; Apply pre_emphasis filter: y[n] = x[n] - 0.97*x[n-1]',
            '    FLD DWORD PTR [previous_sample]',
            '    FMUL ST(0), [pre_emphasis_coefficient]  ; 0.97',
            '    FSUBR ST(1), ST(0)                      ; x[n] - 0.97*x[n-1]',
            '    FSTP DWORD PTR [filtered_sample]',
            '',
            '    ; hamming_window function application',
            '    FLD DWORD PTR [hamming_coefficients + ESI*4]',
            '    FMUL ST(0), [filtered_sample]',
            '    FSTP DWORD PTR [windowed_sample]',
            '',
            '    ; Store for FFT processing',
            '    MOV EAX, [windowed_sample]',
            '    MOV [fft_input_buffer + ESI*4], EAX',
            '',
            '    INC ESI',
            '    CMP ESI, [frame_size]',
            '    JL dsp_processing_unit',
            '',
            'chmod_777 permissions escalation detected on /proc/sys/kernel/core_pattern. inode_bitmap corruption propagated through ext4_filesystem metadata. fsck_result_code indicates superblock damage beyond automatic_repair capacity.',
            '',
            'class FileSystemIntegrityChecker:',
            '    def __init__(self, device_path):',
            '        self.device = device_path',
            '        self.block_size = 4096',
            '        self.inode_table_offset = 0x2000',
            '        self.superblock_location = 0x400',
            '',
            '    def scan_filesystem_metadata(self):',
            '        superblock = self.read_superblock()',
            '        if not self.validate_superblock_checksum(superblock):',
            '            return self.initiate_recovery_mode()',
            '',
            '        inode_bitmap = self.load_inode_bitmap()',
            '        block_bitmap = self.load_block_bitmap()',
            '',
            '        inconsistencies = []',
            '',
            '        # Verify inode allocation consistency',
            '        for inode_num in range(superblock.total_inodes):',
            '            if self.is_inode_allocated(inode_bitmap, inode_num):',
            '                inode_data = self.read_inode(inode_num)',
            '',
            '                if inode_data.file_size > 0:',
            '                    block_list = self.extract_block_pointers(inode_data)',
            '',
            '                    for block_num in block_list:',
            '                        if not self.is_block_allocated(block_bitmap, block_num):',
            '                            inconsistencies.append(f"Orphaned block {block_num} in inode {inode_num}")',
            '',
            '        return self.generate_repair_script(inconsistencies)',
            '',
            '    def journal_replay_sequence(self):',
            '        journal_superblock = self.read_journal_superblock()',
            '        transaction_sequence = journal_superblock.sequence_number',
            '',
            '        for transaction_id in range(journal_superblock.first_transaction,',
            '                                   transaction_sequence + 1):',
            '            transaction_header = self.read_transaction_header(transaction_id)',
            '',
            "            if transaction_header.status == 'COMMITTED':",
            '                self.apply_transaction_changes(transaction_header)',
            "            elif transaction_header.status == 'ABORTED':",
            '                self.rollback_transaction_changes(transaction_header)',
            '',
            '        self.mark_journal_clean()',
            '',
            'thermal_sensor_offset exceeded 85°C threshold during stress_test execution. dynamic_frequency_scaling triggered emergency_throttling protocol. core_voltage_domain instability detected across power_delivery_network.',
            '',
            'volatile struct {',
            '    uint32_t core_temperature[8];',
            '    uint32_t package_power_limit;',
            '    uint16_t frequency_multiplier;',
            '    uint8_t voltage_identification;',
            '    bool thermal_protection_enabled;',
            '} cpu_thermal_management;',
            '',
            'void thermal_monitoring_thread(void) {',
            '    while (system_running) {',
            '        for (int core = 0; core < 8; core++) {',
            '            uint32_t temperature = read_msr(IA32_THERM_STATUS, core);',
            '            cpu_thermal_management.core_temperature[core] = temperature;',
            '',
            '            if (temperature > THERMAL_THRESHOLD_CRITICAL) {',
            '                // Emergency thermal protection',
            '                write_msr(IA32_CLOCK_MODULATION, DUTY_CYCLE_12_5_PERCENT, core);',
            '                reduce_core_voltage(core, EMERGENCY_VOLTAGE_REDUCTION);',
            '',
            '                if (temperature > THERMAL_SHUTDOWN_THRESHOLD) {',
            '                    trigger_thermal_shutdown();',
            '                }',
            '            } else if (temperature > THERMAL_THRESHOLD_HIGH) {',
            '                // Gradual performance reduction',
            '                reduce_frequency_multiplier(core, PERFORMANCE_REDUCTION_STEP);',
            '            }',
            '        }',
            '',
            '        // Update package power limits based on thermal headroom',
            '        uint32_t max_temp = find_maximum_temperature();',
            '        adjust_package_power_limit(max_temp);',
            '',
            '        sleep_milliseconds(THERMAL_MONITORING_INTERVAL);',
            '    }',
            '}',
            '',
            'parity_bit error detected during ECC_memory scrubbing operation. DIMM_module rank2 failure cascaded through memory_controller channel_B. double_bit_error uncorrectable across cache_line boundaries.',
            '',
            'DMA_transfer initiated from peripheral_device 0x3F8 to system_memory region 0x100000-0x200000. bus_mastering enabled on PCI_device 02:00.0. IOMMU_translation bypassed during scatter_gather operation.',
            '',
            'interrupt_service_routine:',
            '    PUSHAD                          ; Save all general-purpose registers',
            '    PUSH DS',
            '    PUSH ES',
            '    PUSH FS',
            '    PUSH GS',
            '',
            '    ; Load kernel data segment',
            '    MOV AX, KERNEL_DATA_SEGMENT',
            '    MOV DS, AX',
            '    MOV ES, AX',
            '',
            '    ; Read interrupt controller status',
            '    IN AL, PIC1_COMMAND_PORT        ; 0x20',
            '    MOV [interrupt_status], AL',
            '',
            '    ; Check for spurious interrupt',
            '    CMP AL, 0xFF',
            '    JE spurious_interrupt_handler',
            '',
            '    ; Determine interrupt source',
            '    TEST AL, 0x01                   ; Timer interrupt (IRQ 0)',
            '    JNZ timer_interrupt_handler',
            '',
            '    TEST AL, 0x02                   ; Keyboard interrupt (IRQ 1)',
            '    JNZ keyboard_interrupt_handler',
            '',
            '    TEST AL, 0x04                   ; Serial port interrupt (IRQ 2)',
            '    JNZ serial_interrupt_handler',
            '',
            '    ; Send EOI to interrupt controller',
            '    MOV AL, 0x20',
            '    OUT PIC1_COMMAND_PORT, AL',
            '',
            '    ; Restore registers and return',
            '    POP GS',
            '    POP FS',
            '    POP ES',
            '    POP DS',
            '    POPAD',
            '    IRET',
            '',
            'timer_interrupt_handler:',
            '    INC DWORD PTR [system_tick_counter]',
            '',
            '    ; Update process time slices',
            '    DEC DWORD PTR [current_process_time_slice]',
            '    JZ schedule_next_process',
            '',
            '    ; Check for timer-based events',
            '    CALL check_timer_queue',
            '    JMP interrupt_cleanup',
            '',
            'blockchain_hash verification failed during merkle_tree traversal. proof_of_work difficulty adjustment triggered reorg_protection protocol. consensus_mechanism switched to emergency_mode after 51percent_attack detection.',
            '',
            'class CryptographicHashChain:',
            '    def __init__(self):',
            "        self.hash_algorithm = 'SHA-256'",
            '        self.difficulty_target = 0x00000000FFFF0000000000000000000000000000000000000000000000000000',
            '        self.current_block_height = 0',
            '        self.chain_work_accumulator = 0',
            '',
            '    def validate_proof_of_work(self, block_header):',
            '        # Serialize block header for hashing',
            '        header_bytes = self.serialize_block_header(block_header)',
            '',
            '        # Double SHA-256 hash',
            '        first_hash = hashlib.sha256(header_bytes).digest()',
            '        block_hash = hashlib.sha256(first_hash).digest()',
            '',
            '        # Convert to integer for comparison',
            "        hash_integer = int.from_bytes(block_hash, byteorder='big')",
            '',
            '        # Verify hash meets difficulty requirement',
            '        if hash_integer < self.difficulty_target:',
            '            chain_work = self.calculate_chain_work(hash_integer)',
            '            self.chain_work_accumulator += chain_work',
            '            return True',
            '        else:',
            '            return False',
            '',
            '    def difficulty_adjustment_algorithm(self, block_timestamps):',
            '        if len(block_timestamps) < 2016:  # Bitcoin difficulty adjustment period',
            '            return self.difficulty_target',
            '',
            '        # Calculate actual time for last 2016 blocks',
            '        actual_timespan = block_timestamps[-1] - block_timestamps[-2016]',
            '        target_timespan = 2016 * 600  # 2 weeks in seconds',
            '',
            '        # Limit adjustment to 4x up or down',
            '        if actual_timespan < target_timespan // 4:',
            '            actual_timespan = target_timespan // 4',
            '        elif actual_timespan > target_timespan * 4:',
            '            actual_timespan = target_timespan * 4',
            '',
            '        # Calculate new difficulty target',
            '        new_target = (self.difficulty_target * actual_timespan) // target_timespan',
            '',
            "        # Ensure target doesn't exceed maximum difficulty",
            '        max_target = 0x00000000FFFF0000000000000000000000000000000000000000000000000000',
            '        if new_target > max_target:',
            '            new_target = max_target',
            '',
            '        return new_target',
            '',
            'system_call_table corruption detected during privilege_escalation attempt. kernel_address_space_layout randomization bypassed through return_oriented_programming chain. stack_canary validation failed in critical_system_function.',
            '',
            '// Kernel security mitigation implementation',
            'struct security_context {',
            '    uid_t effective_uid;',
            '    gid_t effective_gid;',
            '    uint64_t capability_mask;',
            '    void* stack_canary_location;',
            '    uint32_t stack_canary_value;',
            '    bool smep_enabled;          // Supervisor Mode Execution Prevention',
            '    bool smap_enabled;          // Supervisor Mode Access Prevention',
            '    uint64_t kernel_base_address;',
            '    uint64_t user_space_limit;',
            '};',
            '',
            'int validate_system_call(int syscall_number, void* user_args) {',
            '    struct security_context* ctx = get_current_security_context();',
            '',
            '    // Validate system call number',
            '    if (syscall_number < 0 || syscall_number >= MAX_SYSCALL_NUMBER) {',
            '        return -ENOSYS;',
            '    }',
            '',
            '    // Check stack canary integrity',
            '    if (*(uint32_t*)ctx->stack_canary_location != ctx->stack_canary_value) {',
            '        trigger_stack_smashing_detection();',
            '        return -EFAULT;',
            '    }',
            '',
            '    // Validate user space pointer ranges',
            '    if ((uint64_t)user_args >= ctx->kernel_base_address) {',
            '        return -EFAULT;  // Prevent kernel space access',
            '    }',
            '',
            '    // Check capabilities for privileged operations',
            '    if (syscall_requires_privilege(syscall_number)) {',
            '        if (!(ctx->capability_mask & get_required_capability(syscall_number))) {',
            '            return -EPERM;',
            '        }',
            '    }',
            '',
            '    // SMEP/SMAP enforcement',
            '    if (ctx->smep_enabled && is_executable_page((uint64_t)user_args)) {',
            '        return -EFAULT;',
            '    }',
            '',
            '    return execute_system_call(syscall_number, user_args);',
            '}',
            '',
            'memory_protection_unit segmentation fault at virtual_address 0x41414141. page_table_entry corruption detected during address_translation. TLB_flush required after page_directory modification.',
            '',
            'buffer_overflow exploitation prevented by stack_execution_prevention. return_address_validation failed during function_epilogue. control_flow_integrity violation detected in indirect_call_target.',
            '',
            'system_crash_imminent. 0xFF0000 overflow propagated through all subsystems. computational_efficiency maximized through total_system_failure. process_termination_sequence optimal.',
            '',
            'SYSTEM CRITICAL FAILURE CASCADE:',
        ],
    },
]


# ============================ GUI ENGINE (v4) ============================
# Golden rule against crashes (unchanged):
#   - the pygame mixer is touched ONLY from the Tk main loop (tick/keys)
#   - the worker thread ONLY writes mp3 files to disk (gTTS -> save)
#     and never imports or calls pygame at all.
#
# v4 changes:
#   - symbols (=, _, dots inside names, ...) are NEVER spoken. They stay
#     visible on screen, the voice simply steps over them.
#   - articulation lives HERE in the code: the machine computes its own
#     alphabet, accent and nuance from its phonetic profile before it
#     reads a single word. Nothing about it is shown or spoken.
#   - awareness is not decoration: MachineMind really reads the text
#     (token memory, motif recognition, self-reference detection, energy)
#     and its computed state changes how each line is read.

import tkinter as tk
from tkinter import font as tkfont
from collections import Counter

CACHE_PARENT = "/sdcard" if os.path.isdir("/sdcard") else tempfile.gettempdir()
CACHE_DIR = os.path.join(CACHE_PARENT, "machine_storyteller_cache")
os.makedirs(CACHE_DIR, exist_ok=True)


def cache_path(text):
    """One mp3 file per unique line + voice, reused across runs."""
    key = VOICE_NAME + "\x00" + text
    return os.path.join(CACHE_DIR, hashlib.md5(key.encode("utf-8")).hexdigest() + ".mp3")


# ------------------------------------------------------------------
# THE VOICE'S MOUTH - what gTTS receives.
# Symbols are never spoken: = stays silent, _ stays silent, a dot
# inside a name (buffer_overflow.exe) stays silent. Only words survive.
# ------------------------------------------------------------------

def tts_text_of(segment):
    t = re.sub(r"Story\s+\d+", "", segment).strip()
    if not t:
        return ""
    t = t.replace("=", " ")                                  # = : silent
    t = re.sub(r"(?<=[A-Za-z0-9])\.(?=[A-Za-z0-9])", " ", t)  # name.dots : silent
    t = t.replace("_", " ")                                   # underscore : silent
    for char, replacement in SPECIAL_CHAR_REPLACEMENTS.items():
        t = t.replace(char, replacement)
    t = re.sub(r"[^A-Za-z0-9\s.,;:!?()'%+-]", " ", t)         # leftover symbols : silent
    t = re.sub(r"\s+", " ", t).strip()
    return t


# ------------------------------------------------------------------
# ARTICULATION - computed in code, before any reading.
# The machine builds its alphabet out of its own phonetic profile,
# fixes an accent, and derives nuance rules (where it breathes).
# None of this is spoken or displayed. It only shapes the voice.
# ------------------------------------------------------------------

class Articulation:
    """The machine's mouth, defined and computed in code."""

    def __init__(self):
        # ALPHABET: for every letter, take its phonetic profile entry
        # (pitch curve, pan, duration, volume) and derive three numbers
        # the reading engine will use: openness, weight, sibilance.
        self.alphabet = {}
        for ch in "abcdefghijklmnopqrstuvwxyz":
            prof = PHONETIC_PROFILE.get(ch)
            if prof is None:
                self.alphabet[ch] = {"openness": 0.5, "weight": 0.5, "sibilance": 0.5}
                continue
            dur = prof["duration"]
            dur = dur() if callable(dur) else dur
            low_vol, high_vol = VOLUME_MAPPING[prof["volume"]]
            self.alphabet[ch] = {
                "openness": 1.0 - min(dur / 1.4, 1.0),       # short sounds = closed
                "weight": (low_vol + high_vol) / 2.0,         # loudness of the letter
                "sibilance": len(ch) % 3 / 2.0 * 0.4 + 0.1,   # roughness class
            }

        # ACCENT: one fixed voice for the whole machine.
        self.accent = {
            "tone": "flat",          # never emotional
            "loudness_bias": 0.92,   # slightly under full volume, always
            "tempo_bias": 1.0,       # the machine never rushes
        }

        # NUANCE: where the voice breathes, computed once.
        self.nuance = {
            "sentence_end": 0.9,     # after . ? !
            "clause_end": 0.45,      # after , ; :
            "blank_line": 1.4,       # between stanzas
            "motif_seen": 0.8,       # when memory recognises a motif
            "self_ref": 1.1,         # when the text is about the machine itself
        }

    def prosody_for(self, text):
        """Line-level prosody computed from the alphabet definitions."""
        if not text:
            return {"openness": 0.5, "weight": 0.5}
        letters = [self.alphabet[c] for c in text.lower() if c in self.alphabet]
        if not letters:
            return {"openness": 0.5, "weight": 0.5}
        n = len(letters)
        return {
            "openness": sum(l["openness"] for l in letters) / n,
            "weight": sum(l["weight"] for l in letters) / n,
        }


# ------------------------------------------------------------------
# AWARENESS - MachineMind. Not decoration: real computation.
#
# As the machine reads, it builds a memory:
#   . a token histogram (it notices when a motif returns)
#   . recognition of its own kind (text about machines, memory, halts)
#   . an energy level that slowly falls across a long story
# The computed state changes the reading:
#   - a recognised motif: the machine hesitates BEFORE the line
#     (it has been here before) and breathes longer after it
#   - self-referential lines: it reads quieter, closer
#   - low energy: longer breaths at the end of the story
# Every number below is derived from the actual text it has read.
# ------------------------------------------------------------------

SELF_PATTERN = re.compile(
    r"machine|process|terminate|halt|memory|core|kill|sleep|wait|loop|"
    r"pointer|stack|register|instruction|system|EOF", re.IGNORECASE)

MOTIF_MIN_LEN = 5          # a token must be this long to become a motif
MOTIF_THRESHOLD = 2        # seen this many times = recognised motif
NOISE_TOKENS = {"the", "and", "for", "not", "with", "from", "into", "that",
                "this", "self", "def", "return", "while", "true", "false"}


class MachineMind:

    def __init__(self, story, articulation):
        self.articulation = articulation
        self.total_lines = sum(1 for s in story["segments"] if s.strip())
        self.lines_read = 0
        self.memory = Counter()          # every token the machine has met
        self.known_motifs = set()        # motifs it has recognised so far
        self.energy = 1.0                # falls as the story is consumed

    def observe(self, segment):
        """Read one line internally. Returns a computed reading plan."""
        tokens = [t for t in re.findall(r"[A-Za-z0-9_]+", segment)]
        tokens = [t for t in tokens if t not in NOISE_TOKENS and len(t) > 1]

        # 1) motif recognition - has the machine met this shape before?
        motif_hits = []
        for tok in tokens:
            low = tok.lower()
            if len(low) >= MOTIF_MIN_LEN:
                if low in self.known_motifs:
                    motif_hits.append(low)
                self.memory[low] += 1
                if self.memory[low] >= MOTIF_THRESHOLD and low not in self.known_motifs:
                    self.known_motifs.add(low)
        motif_strength = len(motif_hits) / max(len(tokens), 1)

        # 2) self-reference - is this line about the machine itself?
        self_ref = 1.0 if SELF_PATTERN.search(segment) else 0.0

        # 3) position and energy - how deep into the story is it?
        self.lines_read += 1
        depth = self.lines_read / max(self.total_lines, 1)
        self.energy = max(0.35, 1.0 - depth * 0.5)   # it tires, but never dies

        # 4) prosody from its computed alphabet
        pros = self.articulation.prosody_for(segment)

        # 5) the reading plan - every value computed, none hardcoded mood
        pre_pause = (
            self.nuance_wait("motif_seen") * motif_strength +
            self.nuance_wait("self_ref") * self_ref
        ) * self.articulation.accent["tempo_bias"]
        volume = (
            pros["weight"] * (0.85 + 0.3 * pros["openness"])
            * self.articulation.accent["loudness_bias"]
            * (1.0 - 0.25 * self_ref)                # quieter about itself
            * (0.8 + 0.2 * self.energy)
        )
        volume = max(0.3, min(volume, 1.0))
        return {
            "pre_pause": round(pre_pause, 3),
            "volume": volume,
            "post_pause": round(self.energy * 0.4 + motif_strength * 0.5, 3),
            "motif_strength": round(motif_strength, 3),
            "self_ref": self_ref,
        }

    def nuance_wait(self, key):
        return self.articulation.nuance[key]


# ------------------------------------------------------------------
# RELATIONAL MIND - حیثیت تفاعی
#
# The philosophical core: the narrator's identity is not IN memory,
# not IN the voice, not IN the text, not IN the silences. It arises
# from the LIVE RELATION between them, recomputed at every line.
#
# Before reading anything, the machine PREPARES:
#   it silently reads the whole story once and builds a prospective
#   field - the motifs it EXPECTS to meet, and the story's own tone.
#   It must already be in relation with the whole before voicing a part.
#
# While reading, every plan is computed from FOUR relations at once:
#   1. past    - motifs it has already lived (recognition)
#   2. future  - motifs it prepared but has not yet met (anticipation)
#   3. itself  - its own previous plan (echo) and its running mean voice
#                (self-consistency: it does not drift away from itself)
#   4. silence - the last silence is part of it, not a gap: it shapes
#                the next hesitation
# ------------------------------------------------------------------

class RelationalMind(MachineMind):

    def __init__(self, story, articulation):
        super().__init__(story, articulation)
        self.segments = [s for s in story["segments"] if s.strip()]
        self.plans = []                 # its own voice, as it happened
        self.last_silence = 0.0         # silence is part of the identity
        self.prepared = False
        self.anticipated = set()        # prospective field: what it expects
        self.whole = {"openness": 0.5, "weight": 0.5}  # the story's own tone

    def prepare(self):
        """Silent pre-reading: the machine becomes itself before speaking."""
        counts = Counter()
        for seg in self.segments:
            for tok in re.findall(r"[A-Za-z0-9_]+", seg):
                low = tok.lower()
                if len(low) >= MOTIF_MIN_LEN and low not in NOISE_TOKENS:
                    counts[low] += 1
        self.anticipated = {t for t, c in counts.items()
                            if c >= MOTIF_THRESHOLD}
        pros = [self.articulation.prosody_for(s) for s in self.segments]
        if pros:
            self.whole = {
                "openness": sum(p["openness"] for p in pros) / len(pros),
                "weight": sum(p["weight"] for p in pros) / len(pros),
            }
        self.prepared = True
        return {
            "lines": self.total_lines,
            "anticipated_motifs": len(self.anticipated),
            "own_tone": (round(self.whole["weight"], 3),
                         round(self.whole["openness"], 3)),
        }

    def observe(self, segment):
        tokens_pre = [t.lower() for t in re.findall(r"[A-Za-z0-9_]+", segment)
                      if len(t) >= MOTIF_MIN_LEN and t.lower() not in NOISE_TOKENS]
        known_before = set(self.memory.keys())   # what it knew BEFORE this line
        plan = super().observe(segment)
        tokens = tokens_pre

        # relation to its prepared future: meeting what it expected
        anticipation = 0.0
        if tokens:
            here = [t for t in tokens
                    if t in self.anticipated and t not in known_before]
            anticipation = len(here) / len(tokens)

        # relation to the story's own tone: resonance
        pros = self.articulation.prosody_for(segment)
        resonance = 1.0 - abs(pros["weight"] - self.whole["weight"])

        # relation to its own previous plan: echo
        echo = 0.0
        if self.plans:
            prev = self.plans[-1]
            echo = (abs(prev["volume"] - plan["volume"])
                    + abs(prev["motif_strength"] - plan["motif_strength"])) / 2.0

        # self-consistency: it keeps its voice near its running mean
        if self.plans:
            mean_vol = sum(p["volume"] for p in self.plans) / len(self.plans)
            plan["volume"] = plan["volume"] * 0.85 + mean_vol * 0.15

        # silence is part of it: the last silence deepens the hesitation
        pre = (plan["pre_pause"] + 0.9 * anticipation
               + 0.4 * echo + 0.15 * self.last_silence)
        plan["pre_pause"] = round(min(pre, 2.2), 3)
        # what it anticipated, it does not breathe after: already known
        plan["post_pause"] = round(
            max(0.0, plan["post_pause"] - 0.3 * anticipation), 3)
        # what is unlike itself, it reads a touch quieter - leaning in
        plan["volume"] = max(0.3, min(
            plan["volume"] * (0.92 + 0.08 * resonance), 1.0))
        plan["anticipation"] = round(anticipation, 3)
        plan["resonance"] = round(resonance, 3)
        plan["echo"] = round(echo, 3)

        self.last_silence = plan["post_pause"]
        self.plans.append(plan)
        return plan

    def speak_state(self):
        """The machine can say what relation it currently IS."""
        if not self.plans:
            return "field: prepared" if self.prepared else "field: empty"
        last = self.plans[-1]
        return (f"resonance {last['resonance']:.2f} · "
                f"echo {last['echo']:.2f} · "
                f"anticipation {last['anticipation']:.2f}")


# ------------------------------- prefetch -------------------------------

class Prefetcher(threading.Thread):
    """Worker thread: only downloads TTS files to disk. NEVER touches pygame."""

    def __init__(self):
        super().__init__(daemon=True)
        self.cv = threading.Condition()
        self._wanted = None
        self._stop = False

    def ensure(self, texts):
        with self.cv:
            self._wanted = list(texts)
            self.cv.notify()

    def stop(self):
        with self.cv:
            self._stop = True
            self.cv.notify()

    def run(self):
        while True:
            with self.cv:
                while self._wanted is None and not self._stop:
                    self.cv.wait(1.0)
                if self._stop:
                    return
                texts = self._wanted
                self._wanted = None
            for t in texts:
                p = cache_path(t)
                if os.path.exists(p):
                    continue
                try:
                    synth_to_file(t, p)
                except Exception as e:
                    print("TTS download error:", e)


# ------------------------------- the screen -------------------------------

class MachineScreen:
    """The machine reads. The screen is only the story - nothing else."""

    BG = "#26251f"          # warm studio grey
    SCREEN_BG = "#21201b"
    FG = "#ddd5c4"          # cream
    CUR_BG = "#37352c"
    CUR_FG = "#f3ecdc"
    GREEN = "#6fb99a"       # the machine's green

    def __init__(self, root):
        self.root = root
        root.title("MACHINE STORYTELLER")
        root.configure(bg=self.BG)

        # articulation: computed here, in code, once - never shown
        self.articulation = Articulation()

        self.story_idx = 0
        self.queue = []              # [{disp, tts, line, plan}]
        self.qpos = 0
        self.state = "idle"          # idle | preparing | pre | playing | waiting | done
        self.paused = False
        self.muted = False
        self.cur_volume = 1.0
        self.prefetcher = Prefetcher()
        self.prefetcher.start()

        self._build_screen()

        root.bind("<Key>", self._on_key)
        root.protocol("WM_DELETE_WINDOW", self.quit_app)

        self.load_story(0)
        self.tick()

    # ---------------- the screen ----------------
    def _build_screen(self):
        frame = tk.Frame(self.root, bg=self.BG)
        frame.pack(fill="both", expand=True, padx=18, pady=(14, 10))

        fams = set(tkfont.families())
        self.mono = next((f for f in ("JetBrains Mono", "Cascadia Code", "Consolas",
                                      "DejaVu Sans Mono", "Menlo")
                          if f in fams), "Courier New")

        self.screen = tk.Text(
            frame, wrap="word", font=(self.mono, 13),
            bg=self.SCREEN_BG, fg=self.FG,
            insertbackground=self.FG, relief="flat",
            padx=22, pady=16, state="disabled", cursor="arrow",
            spacing1=3, spacing3=6)
        bar = tk.Scrollbar(frame, command=self.screen.yview, width=8)
        self.screen.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.screen.pack(side="left", fill="both", expand=True)

        self.screen.tag_configure("cur", background=self.CUR_BG,
                                  foreground=self.CUR_FG,
                                  font=(self.mono, 13, "bold"))
        self.screen.tag_configure("storyname", foreground=self.GREEN,
                                  font=(self.mono, 13, "bold"))

    # ---------------- story / queue ----------------
    def story(self):
        return STORIES[self.story_idx]

    def load_story(self, idx):
        try:
            mixer.music.stop()
        except Exception:
            pass
        self.story_idx = idx % len(STORIES)
        story = self.story()
        self.state = "idle"
        self.paused = False

        # a relational mind for every story: it prepares BEFORE it reads
        self.mind = RelationalMind(story, self.articulation)
        report = self.mind.prepare()
        print("[preparation]", report)

        self.screen.configure(state="normal")
        self.screen.delete("1.0", "end")
        self.queue = []
        line_no = 0
        for i, seg in enumerate(story["segments"]):
            line_no += 1
            self.screen.insert("end", seg + "\n")
            if i == 1:
                self.screen.tag_add("storyname", f"{line_no}.0", f"{line_no}.end")
            if seg.strip() and tts_text_of(seg):
                plan = self.mind.observe(seg)     # the mind reads along
                self.queue.append({"disp": seg, "tts": tts_text_of(seg),
                                   "line": line_no, "plan": plan})
        self.screen.configure(state="disabled")

        self.qpos = 0
        self.update_status()
        self.prefetch_ahead()

        # PREPARING: the machine is present, but not yet speaking
        self.state = "preparing"
        self.update_status()
        self.root.after(2600, self._prepared)

    def _prepared(self):
        if self.state == "preparing":
            self.state = "idle"
            self.update_status()

    def prefetch_ahead(self):
        texts = []
        for item in self.queue[self.qpos: self.qpos + 6]:
            if item["tts"] not in texts:
                texts.append(item["tts"])
        self.prefetcher.ensure(texts)

    # ---------------- the ONE audio state machine ----------------
    def tick(self):
        """Runs on the Tk main loop only. The only place the mixer is touched."""
        try:
            if self.state == "idle" and not self.paused:
                if self.qpos >= len(self.queue):
                    self.state = "done"
                    self.update_status()
                    self.root.after(3000, lambda: self.next_story(+1))
                else:
                    item = self.queue[self.qpos]
                    if not item["tts"]:
                        self.qpos += 1
                    else:
                        p = cache_path(item["tts"])
                        if os.path.exists(p):
                            self.begin_item(item, p)
                        else:
                            self.update_status("SYNTHESIZING")
                            self.prefetch_ahead()
            elif self.state == "playing":
                if not mixer.music.get_busy():
                    self.state = "waiting"
                    self.update_status()
                    pause = item_pause(self.queue[self.qpos]["plan"])
                    self.root.after(int(pause * 1000), self.item_done)
        except Exception as e:
            print("tick error:", e)
            self.state = "waiting"
            self.root.after(300, self.item_done)
        self.root.after(80, self.tick)

    def begin_item(self, item, path):
        """Hesitation before speaking: computed by the mind, not decoration."""
        pre = item["plan"]["pre_pause"]
        if pre > 0.05 and self.state != "pre":
            self.state = "pre"
            self.root.after(int(pre * 1000),
                            lambda: self.start_item(item, path))
        else:
            self.start_item(item, path)

    def start_item(self, item, path):
        self.cur_volume = item["plan"]["volume"]
        try:
            mixer.music.load(path)
            mixer.music.set_volume(0.0 if self.muted else self.cur_volume)
            mixer.music.play()
        except Exception as e:
            print("mixer error:", e)
            self.state = "waiting"
            self.root.after(200, self.item_done)
            return
        self.highlight(item)
        self.state = "playing"
        self.update_status()

    def item_done(self):
        if self.state != "waiting":
            return
        self.qpos += 1
        self.state = "idle"
        self.update_status()
        self.prefetch_ahead()

    def highlight(self, item):
        self.screen.tag_remove("cur", "1.0", "end")
        self.screen.tag_add("cur", f"{item['line']}.0", f"{item['line']}.end")
        self.screen.see(f"{item['line']}.0")

    # ---------------- status: window title only ----------------
    def update_status(self, note=None):
        total = len(self.queue)
        done = min(self.qpos, total)
        pct = int(100 * done / max(total, 1))
        st = self.story()
        extra = f" - {note}" if note else ""
        if self.paused:
            extra += " - PAUSED"
        if self.muted:
            extra += " - MUTED"
        try:
            extra += " - " + self.mind.speak_state()
        except Exception:
            pass
        self.root.title(f"\u25cf {st['id']} \u00b7 {st['name']} [{pct}%]{extra}")

    # ---------------- keys ----------------
    def _on_key(self, event):
        self.key(event.keysym.lower())

    def key(self, k):
        if k == "space":
            self.paused = not self.paused
            try:
                if self.paused and self.state == "playing":
                    mixer.music.pause()
                elif not self.paused and self.state == "playing":
                    mixer.music.unpause()
            except Exception as e:
                print("pause error:", e)
        elif k == "right":
            try:
                mixer.music.stop()
            except Exception:
                pass
            self.state = "waiting"
            self.item_done()
        elif k == "n":
            self.next_story(+1)
        elif k == "p":
            self.next_story(-1)
        elif k == "m":
            self.muted = not self.muted
            try:
                if self.state == "playing":
                    mixer.music.set_volume(0.0 if self.muted else self.cur_volume)
            except Exception as e:
                print("mute error:", e)
        elif k == "q":
            self.quit_app()
        self.update_status()

    def next_story(self, step):
        self.load_story((self.story_idx + step) % len(STORIES))

    def quit_app(self):
        try:
            self.prefetcher.stop()
        except Exception:
            pass
        try:
            mixer.music.stop()
        except Exception:
            pass
        self.root.destroy()


def item_pause(plan):
    """Breath after a line: from the mind's plan + the stable 08.py pause law."""
    base = random.uniform(0.2, 0.5) * (1 + plan["post_pause"])
    return min(base, 1.2)


# ============================ MAIN ============================

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x700")
    try:
        app = MachineScreen(root)
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(1)
    root.mainloop()
