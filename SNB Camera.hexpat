import std.core;

struct NSIF { // format header
    char header[4];
    u32 size;
    u32 unknown1; //appears to be 1 in all snb files
    u32 nsmcIndex;
    u32 nsmcSize;
    u32 nof0Index;
    u32 nof0Size;
    u32 unknown2; //appears to be 1 in all snb files
};

enum TrackName : u32 {
    POS_X = 0x00000101,
    POS_Y = 0x00000201,
    POS_Z = 0x00000401,
    TGT_X = 0x00040001,
    TGT_Y = 0x00080001,
    TGT_Z = 0x00100001,
    ROLL = 0x00200012,
    SCENE = 0x02000110
};

struct KeyframePos {
    float frame;
    float pos;
};

struct KeyframeRoll {
    u16 frame;
    s16 rot;
};

struct KeyframeInfoIndex {
    u16 index;
    u16 unknown; // padding
};

struct KeyframeInfo {
    TrackName name;
    u32 unknown1; // always 02 00 02 00
    u32 unknown2; // padding
    float startFrame;
    float endFrame;
    float trackStart;
    float trackEnd;
    u32 numKeys;
    u32 dataSize;
    u32 unknown3; // padding
};

struct SceneData {
    TrackName name;
    float startFrame;
    float endFrame;
    u32 tracks;
    u32 keyframeOffset;
    float fps;
    u32 unknown1; // padding
    u32 unknown2; // padding
};

struct NSMC { // keyframe header
    char header[4];
    u32 size;
    u32 sceneDataOffset;
    u32 unknown; // padding
};

struct NOF0 { // indexes of keyframe descriptors
    char header[4];
    u32 size;
    u32 numInfo;
    u32 unknown; // padding
    KeyframeInfoIndex info[numInfo];
};

struct NEND { // end of file
    char header[4];
    u32 size;
    u32 unknown1; // padding
    u32 unknown2; // padding
};

NSIF nsif @ 0x00;
NSMC nsmc @ nsif.nsmcIndex;
NOF0 nof0 @ nsif.nof0Index;

SceneData scene @ nsif.nsmcIndex + nsmc.sceneDataOffset;
KeyframeInfo info[scene.tracks] @ nsif.nsmcIndex + scene.keyframeOffset;

struct KeyframeTrack{
    u32 i = std::core::array_index();
    if (info[i].dataSize == 8) {
        KeyframePos keys[info[i].numKeys];
    } else {
        KeyframeRoll keys[info[i].numKeys];
    }
};
KeyframeTrack tracks[scene.tracks] @ nsif.nsmcIndex + 0x10;

NEND nend @ nsif.nof0Index + nsif.nof0Size;