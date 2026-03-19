from src.utils import format_duration


def calculate_overlap(seg1_start, seg1_end, seg2_start, seg2_end):
    """
    Calcula el solapamiento entre dos segmentos.
    Retorna la duración del solapamiento en segundos.
    """
    overlap_start = max(seg1_start, seg2_start)
    overlap_end = min(seg1_end, seg2_end)
    
    if overlap_end > overlap_start:
        return overlap_end - overlap_start
    return 0


def merge_transcription_diarization(transcription_segments, diarization_segments):
    """
    Fusiona la transcripción con la diarización.
    
    Para cada segmento de Whisper, asigna el speaker_id de pyannote
    con mayor solapamiento temporal.
    
    Retorna lista de bloques de diálogo con:
    - timestamp: HH:MM:SS
    - speaker: speaker_id
    - text: texto del bloque
    """
    merged_blocks = []
    
    for seg in transcription_segments:
        seg_start = seg['start']
        seg_end = seg['end']
        seg_text = seg['text']
        
        best_speaker = "SPEAKER_??"
        best_overlap = 0
        
        for diar_seg in diarization_segments:
            diar_start = diar_seg['start']
            diar_end = diar_seg['end']
            speaker = diar_seg['speaker']
            
            overlap = calculate_overlap(seg_start, seg_end, diar_start, diar_end)
            
            if overlap > best_overlap:
                best_overlap = overlap
                best_speaker = speaker
        
        timestamp = format_duration(seg_start)
        
        merged_blocks.append({
            'timestamp': timestamp,
            'speaker': best_speaker,
            'text': seg_text
        })
    
    grouped_blocks = group_consecutive_speakers(merged_blocks)
    
    return grouped_blocks


def group_consecutive_speakers(blocks):
    """
    Agrupa segmentos consecutivos del mismo speaker en bloques de diálogo.
    """
    if not blocks:
        return []
    
    grouped = []
    current_block = {
        'timestamp': blocks[0]['timestamp'],
        'speaker': blocks[0]['speaker'],
        'text': blocks[0]['text']
    }
    
    for i in range(1, len(blocks)):
        if blocks[i]['speaker'] == current_block['speaker']:
            current_block['text'] += " " + blocks[i]['text']
        else:
            grouped.append(current_block)
            current_block = {
                'timestamp': blocks[i]['timestamp'],
                'speaker': blocks[i]['speaker'],
                'text': blocks[i]['text']
            }
    
    grouped.append(current_block)
    
    return grouped
