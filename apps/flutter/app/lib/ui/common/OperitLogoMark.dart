// ignore_for_file: file_names

import 'package:flutter/material.dart';

/// Brand mark shown across the app (startup, drawer, about, toast, share).
/// Uses the 安阳字都 brand logo image; kept the class name/API for compatibility
/// with all existing call sites.
class OperitLogoMark extends StatelessWidget {
  const OperitLogoMark({
    super.key,
    this.size = 32,
    this.contentScale = 0.88,
    this.color = const Color(0xFF3882C7),
  });

  final double size;
  final double contentScale;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return SizedBox.square(
      dimension: size,
      child: Padding(
        padding: EdgeInsets.all(size * (1 - contentScale) / 2),
        child: Image.asset(
          'assets/images/ayagent_logo.png',
          fit: BoxFit.contain,
          filterQuality: FilterQuality.high,
        ),
      ),
    );
  }
}
