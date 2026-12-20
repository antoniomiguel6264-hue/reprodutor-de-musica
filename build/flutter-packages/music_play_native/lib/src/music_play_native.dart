import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';

class MusicPlayNativeControl extends StatelessWidget {
  final Control control;

  const MusicPlayNativeControl({
    super.key,
    required this.control,
  });

  @override
  Widget build(BuildContext context) {
    String text = control.getString("value", "")!;
    Widget myControl = Text(text);

    return LayoutControl(control: control, child: myControl);
  }
}
