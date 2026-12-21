using System.Collections.Generic;
using UnityEngine.Playables;

namespace UnityEngine.Timeline
{
    // PlayableAsset and PlayableBehaviour come from UnityEngine.CoreModule.
    public class TimelineAsset : PlayableAsset
    {
        public override Playable CreatePlayable(PlayableGraph graph, GameObject go) => default;
        public int outputTrackCount => default;
        public TrackAsset GetOutputTrack(int index) => default;
        public IEnumerable<TrackAsset> GetOutputTracks() => default;
        public T CreateTrack<T>() where T : TrackAsset, new() => default;
        public T CreateTrack<T>(string trackName) where T : TrackAsset, new() => default;
        public T CreateTrack<T>(TrackAsset parent, string trackName) where T : TrackAsset, new() => default;
    }

    public abstract class TrackAsset : PlayableAsset
    {
        public override Playable CreatePlayable(PlayableGraph graph, GameObject go) => default;
        public bool muted { get; set; }
        public IEnumerable<TimelineClip> GetClips() => default;
        public TimelineClip CreateDefaultClip() => default;
    }

    public class TimelineClip
    {
        public double start { get; set; }
        public double duration { get; set; }
        public double end => default;
        public string displayName { get; set; }
    }
}
