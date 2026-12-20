import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';

import 'music_play_native_service.dart';

class Extension extends FletExtension {
  @override
  FletService? createService(Control control) {
    switch (control.type) {
      case "MusicPlayNative":
        return MusicPlayNativeService(control: control);
      default:
        return null;
    }
  }

  @override
  Widget? createWidget(Key? key, Control control) {
    return null;
  }
}
