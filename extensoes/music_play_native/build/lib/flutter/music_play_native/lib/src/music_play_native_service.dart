
import 'dart:async';

import 'package:audio_service/audio_service.dart';
import 'package:flet/flet.dart';
import 'package:just_audio/just_audio.dart';

class MusicPlayNativeService extends FletService {
  MusicPlayNativeService({required super.control});

  late Future<MusicPlayAudioHandler> _handlerFuture;

  @override
  void init() {
    super.init();

    _handlerFuture = _initializeAudio();

    control.addInvokeMethodListener(_onInvokeMethod);

    print('[MusicPlayNative] Serviço iniciado.');
  }

  Future<MusicPlayAudioHandler> _initializeAudio() async {
    final handler = await AudioService.init(
      builder: () => MusicPlayAudioHandler(),
      config: const AudioServiceConfig(
        androidNotificationChannelId: 'com.musicplay.audio',
        androidNotificationChannelName: 'Music Play',
        androidNotificationOngoing: true,
      ),
    );

    return handler as MusicPlayAudioHandler;
  }

  Future<dynamic> _onInvokeMethod(
    String name,
    dynamic args,
  ) async {
    final handler = await _handlerFuture;
    final data = args is Map ? args : const {};

    switch (name) {
      case 'play':
        await handler.playFile(
          data['path'].toString(),
          data['title']?.toString() ?? 'Music Play',
          data['artist']?.toString() ?? '',
        );
        break;

      case 'pause':
        await handler.pause();
        break;

      case 'resume':
        await handler.play();
        break;

      case 'stop':
        await handler.stop();
        break;

      case 'seek':
        await handler.seek(
          Duration(
            milliseconds: (data['position_ms'] as num).toInt(),
          ),
        );
        break;

      case 'set_volume':
        await handler.setPlayerVolume(
          (data['volume'] as num).toDouble(),
        );
        break;

      default:
        print('[MusicPlayNative] Comando desconhecido: $name');
    }

    return null;
  }

  @override
  void dispose() {
    control.removeInvokeMethodListener(_onInvokeMethod);
    super.dispose();
  }
}

class MusicPlayAudioHandler extends BaseAudioHandler
    with SeekHandler {
  final AudioPlayer player = AudioPlayer();

  MusicPlayAudioHandler() {
    player.playbackEventStream.listen((event) {
      _updatePlaybackState(event);
    });
  }

  Future<void> playFile(
    String path,
    String title,
    String artist,
  ) async {
    mediaItem.add(
      MediaItem(
        id: path,
        title: title,
        artist: artist,
      ),
    );

    await player.setFilePath(path);
    unawaited(player.play());
  }

  void _updatePlaybackState(PlaybackEvent event) {
    final processingState = switch (player.processingState) {
      ProcessingState.idle => AudioProcessingState.idle,
      ProcessingState.loading => AudioProcessingState.loading,
      ProcessingState.buffering => AudioProcessingState.buffering,
      ProcessingState.ready => AudioProcessingState.ready,
      ProcessingState.completed => AudioProcessingState.completed,
    };

    playbackState.add(
      PlaybackState(
        controls: [
          if (player.playing)
            MediaControl.pause
          else
            MediaControl.play,
          MediaControl.stop,
        ],
        androidCompactActionIndices: const [0, 1],
        systemActions: const {
          MediaAction.seek,
          MediaAction.seekForward,
          MediaAction.seekBackward,
        },
        processingState: processingState,
        playing: player.playing,
        updatePosition: event.updatePosition,
        bufferedPosition: event.bufferedPosition,
        speed: player.speed,
      ),
    );
  }

  @override
  Future<void> play() async {
    await player.play();
  }

  @override
  Future<void> pause() async {
    await player.pause();
  }

  @override
  Future<void> stop() async {
    await player.stop();
    await super.stop();
  }

  @override
  Future<void> seek(Duration position) async {
    await player.seek(position);
  }

  Future<void> setPlayerVolume(double volume) async {
    await player.setVolume(
      volume.clamp(0.0, 1.0),
    );
  }
}
