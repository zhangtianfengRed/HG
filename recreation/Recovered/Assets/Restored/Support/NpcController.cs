using UnityEngine;

namespace ExposureUnnoticed2.Object3D.NPC.Script {
// Minimal NPC runtime: identity, distance tracking and strangeness flags used by NpcManager/NpcDirectionPanelView.
public class NpcController : MonoBehaviour {
    public int id;
    public Transform Transform {get; private set;}
    public GameObject GameObject {get; private set;}
    public bool IsRiseStrangeness {get; private set;}
    public float PlayerDistance {get; private set;}
    public CharacterController characterController;
    public bool isDisplay = true;
    public float sightRange = 8f;
    public Transform[] patrolPoints;
    public int patrolIndex;
    public float patrolSpeed = 1.1f;

    void Awake() {
        Transform = transform;
        GameObject = gameObject;
        if(!characterController) characterController = GetComponent<CharacterController>();
    }

    public void Initialize(int newId, Transform[] route = null) {
        id = newId;
        patrolPoints = route;
    }

    public void SetRiseStrangeness(bool rise) { IsRiseStrangeness = rise; }

    void Update() {
        var player = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
        if(!player) return;
        PlayerDistance = Vector3.Distance(player.transform.position, transform.position);
        IsRiseStrangeness = PlayerDistance < sightRange;
        // Simple patrol along assigned route points.
        if(patrolPoints != null && patrolPoints.Length > 0) {
            var target = patrolPoints[patrolIndex % patrolPoints.Length];
            if(target) {
                Vector3 to = target.position - transform.position;
                to.y = 0f;
                if(to.magnitude < 0.3f) patrolIndex++;
                else {
                    Vector3 dir = to.normalized;
                    transform.position += dir * patrolSpeed * Time.deltaTime;
                    transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(dir), Time.deltaTime * 4f);
                }
            }
        }
    }
}
}
