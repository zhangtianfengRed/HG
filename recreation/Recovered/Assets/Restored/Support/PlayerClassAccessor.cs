using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Lightweight accessor resolving the player's core components once; mirrors the native PlayerClassAccessor role.
public class PlayerClassAccessor : MonoBehaviour {
    public Animator Animator {get; private set;}
    public Transform Transform {get; private set;}
    public Transform AvatorTransform {get; private set;}
    public GameObject GameObject {get; private set;}
    public CharacterController CharacterController {get; private set;}
    public AudioSource AudioSource {get; private set;}
    public PlayerController Player {get; private set;}
    public PlayerLocomotion PlayerLocomotion {get; private set;}
    public PlayerStateModel PlayerState {get; private set;}
    public PlayerAnimationParameter PlayerAnimationParameter {get; private set;}
    public PlayerAnimationReceiver PlayerAnimationReceiver {get; private set;}
    public PlayerAvatarObjectReferencer PlayerAvatarObjectReferencer {get; private set;}
    public PlayerObjectReferencer PlayerObjectReferencer {get; private set;}

    public static PlayerClassAccessor Create(PlayerController player) {
        var pca = player.GetComponent<PlayerClassAccessor>();
        if(!pca) pca = player.gameObject.AddComponent<PlayerClassAccessor>();
        pca.Bind(player);
        return pca;
    }

    public void Bind(PlayerController player) {
        Player = player;
        Transform = player.transform;
        GameObject = player.gameObject;
        CharacterController = player.GetComponent<CharacterController>();
        Animator = player.GetComponentInChildren<Animator>(true);
        if(Animator) AvatorTransform = Animator.transform;
        AudioSource = player.GetComponent<AudioSource>();
        PlayerLocomotion = player.GetComponent<PlayerLocomotion>();
        PlayerState = player.GetComponent<PlayerStateModel>();
        PlayerAnimationParameter = player.GetComponentInChildren<PlayerAnimationParameter>(true);
        PlayerAnimationReceiver = player.GetComponentInChildren<PlayerAnimationReceiver>(true);
        PlayerAvatarObjectReferencer = player.GetComponentInChildren<PlayerAvatarObjectReferencer>(true);
        PlayerObjectReferencer = player.GetComponent<PlayerObjectReferencer>();
    }
}
}
